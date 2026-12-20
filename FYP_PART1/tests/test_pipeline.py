import ast
import hashlib
import json

import pandas as pd
import pytest

from config import CONFIDENCE_MODELS_DIR, FILES, PROJECT_ROOT, TARGET_CONFIDENCE
from config import FEATURES, GROUP_COL, LABELS, PROCESSED_DATA_DIR
from src.models.training import grouped_folds
from src.data.load_data import load_raw_dataset
from src.inference.predict import BehavioralPredictor


@pytest.mark.parametrize("target", FEATURES)
def test_dataset(target):
    """Verify processed train/test splits preserve row counts, columns, and participant isolation."""
    raw = load_raw_dataset(target)
    prefix = target.split("_")[0]
    train, test = [
        pd.read_csv(PROCESSED_DATA_DIR / f"{prefix}_{part}.csv")
        for part in ("train", "test")
    ]
    assert len(raw) == 4886 and raw[GROUP_COL].nunique() == 103
    assert len(train) == 3885 and len(test) == 1001
    assert len(train) + len(test) == len(raw)
    columns = [GROUP_COL, *FEATURES[target], target]
    for split in (train, test):
        expected = raw.loc[raw[GROUP_COL].isin(split[GROUP_COL]), columns]
        pd.testing.assert_frame_equal(split, expected.reset_index(drop=True))
    assert set(train[GROUP_COL]) | set(test[GROUP_COL]) == set(raw[GROUP_COL])
    validated = []
    for fit, valid in grouped_folds(train, target):
        assert set(train.iloc[fit][GROUP_COL]).isdisjoint(train.iloc[valid][GROUP_COL])
        assert len(fit) + len(valid) == len(train)
        validated.extend(valid)
    assert sorted(validated) == train.index.tolist()
    # No participant may appear in both train and test
    assert set(train[GROUP_COL]).isdisjoint(test[GROUP_COL])
    assert list(train) == [GROUP_COL, *FEATURES[target], target]
    assert set(train[target]) == set(LABELS[target])


def test_flutter_record():
    """Verify end-to-end inference on normal, single-key, and invalid Flutter JSON records."""
    record = dict(response_start_ms=3000, trial_completion_ms_per_keypress=9000 / 7,
                  typing_duration_ms_per_keypress=4800 / 7, keypresses_per_minute=75,
                  mean_interkey_ms=800, median_interkey_ms=400, max_interkey_ms=2500,
                  std_interkey_ms=896.289, backspace_rate=0.142857,
                  micro_pause_ratio=2 / 7, pause_ratio=2 / 7, mean_pause_ms=2000,
                  post_typing_delay_ms=1200)
    predictor = BehavioralPredictor()
    output = predictor.predict(record)
    for target in FEATURES:
        assert output[target] in LABELS[target]
    assert set(output) == {"confidence_rating", "confidence_class_id", "confidence_category",
                           "confidence_probabilities", "disclaimer"}
    assert predictor.predict(dict(record, participant_id=1, confidence_rating=7)) == output
    # Single-key responses have null timing fields and should still be scored via median imputation
    record.update(typing_duration_ms_per_keypress=0, keypresses_per_minute=None,
                  mean_interkey_ms=None, median_interkey_ms=None, max_interkey_ms=None,
                  std_interkey_ms=None, backspace_rate=0, micro_pause_ratio=0,
                  pause_ratio=0, mean_pause_ms=0, post_typing_delay_ms=0)
    assert predictor.predict(record)["confidence_rating"] in LABELS["confidence_rating"]
    # Missing required feature must raise ValueError
    del record["pause_ratio"]
    with pytest.raises(ValueError):
        predictor.predict(record)


def test_export_contract_and_model_provenance():
    source = FILES[TARGET_CONFIDENCE]
    expected = list(load_raw_dataset(TARGET_CONFIDENCE).columns[2:-1])
    assert FEATURES[TARGET_CONFIDENCE] == expected
    dart = PROJECT_ROOT.parent / "flutter_app/lib/core/constants/app_constants.dart"
    declaration = dart.read_text(encoding="utf8").split("confidenceFeatures = ")[1].split(";")[0]
    assert ast.literal_eval(declaration) == expected
    metadata = json.loads((CONFIDENCE_MODELS_DIR / "metadata.json").read_text())
    assert metadata["dataset"] == source.name
    assert metadata["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()
    assert metadata["raw_input_features"] == expected
    assert list(BehavioralPredictor().confidence_model.feature_names_in_) == expected


def test_saved_holdout_score():
    from sklearn.metrics import f1_score

    test = pd.read_csv(PROCESSED_DATA_DIR / "confidence_test.csv")
    metadata = json.loads((CONFIDENCE_MODELS_DIR / "metadata.json").read_text())
    model = BehavioralPredictor().confidence_model
    predicted = model.predict(test[FEATURES[TARGET_CONFIDENCE]])
    score = f1_score(test[TARGET_CONFIDENCE], predicted, average="macro")
    assert round(score, 4) == metadata["test_metrics"]["macro_f1"]
