"""Reproducible ML feature-engineering pipeline: raw_data.csv -> confidence_typing_features.csv.

Transforms raw PsychoPy/PsyToolkit trial logs into per-trial keystroke dynamics
features without cross-trial or train/test data leakage.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from config import CONFIDENCE_BIN_MAP, FEATURES, FILES, GROUP_COL, TARGET_CONFIDENCE
from src.data.validate_data import validate_dataset

logger = logging.getLogger(__name__)

MICRO_PAUSE_THRESHOLD_MS = 500.0
PAUSE_THRESHOLD_MS = 1000.0
REQUIRED_RAW_COLUMNS = {
    "UserID",
    "QuestionID",
    "Phase",
    "FirstKeyLatency",
    "TrialCompletionTime",
    "Response.key",
    "Key.rt",
    "Confidence",
}
OUTPUT_COLUMNS = [
    GROUP_COL,
    "question_id",
    *FEATURES[TARGET_CONFIDENCE],
    TARGET_CONFIDENCE,
]


def _extract_trial_features(
    keys: list[str],
    rts_sec: list[float],
    first_key_latency_sec: float,
    trial_completion_sec: float,
) -> dict[str, float | int] | None:
    """Compute per-trial keystroke dynamics features; return None if timestamps are corrupted."""
    if not keys or len(keys) != len(rts_sec):
        return None

    # Exclude the trailing submission 'return' key so typing metrics reflect composition only.
    if keys[-1] == "return":
        keys = keys[:-1]
        rts_sec = rts_sec[:-1]

    if not keys:
        return None

    rts_ms = np.asarray(rts_sec, dtype=float) * 1000.0
    interkey_ms = np.diff(rts_ms)

    # Reject corrupted trials with non-monotonic hardware/logging timestamps.
    if interkey_ms.size > 0 and np.any(interkey_ms < 0):
        return None

    keypress_count = len(keys)
    typing_duration_ms = float(rts_ms[-1] - rts_ms[0]) if keypress_count > 1 else 0.0

    # Leave timing/speed undefined (NaN) for single-key trials so fold-local
    # SimpleImputer(strategy="median") handles them without train/test leakage.
    if keypress_count > 1 and typing_duration_ms > 0:
        keypresses_per_minute = (keypress_count - 1) / (typing_duration_ms / 60000.0)
    else:
        keypresses_per_minute = np.nan

    mean_interkey_ms = float(np.mean(interkey_ms)) if interkey_ms.size > 0 else np.nan
    median_interkey_ms = float(np.median(interkey_ms)) if interkey_ms.size > 0 else np.nan
    max_interkey_ms = float(np.max(interkey_ms)) if interkey_ms.size > 0 else np.nan
    std_interkey_ms = float(np.std(interkey_ms, ddof=0)) if interkey_ms.size > 0 else np.nan

    backspace_count = sum(1 for k in keys if k == "backspace")
    backspace_rate = backspace_count / keypress_count

    micro_pause_count = int(np.sum(interkey_ms >= MICRO_PAUSE_THRESHOLD_MS))
    micro_pause_ratio = micro_pause_count / keypress_count

    pauses = interkey_ms[interkey_ms >= PAUSE_THRESHOLD_MS]
    pause_count = int(pauses.size)
    pause_ratio = pause_count / keypress_count
    mean_pause_ms = float(np.mean(pauses)) if pause_count > 0 else 0.0

    trial_completion_ms = float(trial_completion_sec) * 1000.0
    post_typing_delay_ms = max(0.0, trial_completion_ms - float(rts_ms[-1]))
    return {
        "response_start_ms": round(float(first_key_latency_sec) * 1000.0, 3),
        "trial_completion_ms_per_keypress": round(trial_completion_ms / keypress_count, 3),
        "typing_duration_ms_per_keypress": round(typing_duration_ms / keypress_count, 3),
        "keypresses_per_minute": round(keypresses_per_minute, 6) if not np.isnan(keypresses_per_minute) else np.nan,
        "mean_interkey_ms": round(mean_interkey_ms, 3) if not np.isnan(mean_interkey_ms) else np.nan,
        "median_interkey_ms": round(median_interkey_ms, 3) if not np.isnan(median_interkey_ms) else np.nan,
        "max_interkey_ms": round(max_interkey_ms, 3) if not np.isnan(max_interkey_ms) else np.nan,
        "std_interkey_ms": round(std_interkey_ms, 3) if not np.isnan(std_interkey_ms) else np.nan,
        "backspace_rate": round(backspace_rate, 6),
        "micro_pause_ratio": round(micro_pause_ratio, 6),
        "pause_ratio": round(pause_ratio, 6),
        "mean_pause_ms": round(mean_pause_ms, 3),
        "post_typing_delay_ms": round(post_typing_delay_ms, 3),
    }


def extract_confidence_features(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Extract and validate per-trial keystroke features from a raw_data DataFrame."""
    missing_cols = REQUIRED_RAW_COLUMNS - set(raw_df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns in raw dataset: {sorted(missing_cols)}")

    # Only FinalTest trials carry self-reported Confidence ratings (1-7).
    ft_df = raw_df.loc[raw_df["Phase"] == "FinalTest"].copy()
    ft_df = ft_df.dropna(subset=["Confidence", "Response.key", "Key.rt", "FirstKeyLatency", "TrialCompletionTime"])

    # Deterministic participant anonymization for group-aware CV / holdout splitting.
    unique_users = sorted(ft_df["UserID"].astype(str).unique())
    user_map = {uid: f"P{idx + 1:03d}" for idx, uid in enumerate(unique_users)}
    ft_df[GROUP_COL] = ft_df["UserID"].astype(str).map(user_map)

    records: list[dict] = []
    dropped_corrupted = 0

    for _, row in ft_df.iterrows():
        try:
            keys = json.loads(row["Response.key"])
            rts = json.loads(row["Key.rt"])
        except (TypeError, json.JSONDecodeError):
            dropped_corrupted += 1
            continue

        feats = _extract_trial_features(
            keys=keys,
            rts_sec=rts,
            first_key_latency_sec=row["FirstKeyLatency"],
            trial_completion_sec=row["TrialCompletionTime"],
        )
        if feats is None:
            dropped_corrupted += 1
            logger.warning(
                "Dropped corrupted trial: participant=%s question_id=%s",
                row[GROUP_COL],
                row["QuestionID"],
            )
            continue

        rating = int(row["Confidence"])
        if rating not in CONFIDENCE_BIN_MAP:
            dropped_corrupted += 1
            continue

        records.append({
            GROUP_COL: row[GROUP_COL],
            "question_id": int(row["QuestionID"]),
            **feats,
            TARGET_CONFIDENCE: rating,
        })

    out_df = pd.DataFrame(records, columns=OUTPUT_COLUMNS)

    # Validate against the downstream FYP_PART1 data contract (temporarily binning target).
    binned = out_df.copy()
    binned[TARGET_CONFIDENCE] = binned[TARGET_CONFIDENCE].map(CONFIDENCE_BIN_MAP).astype(int)
    validate_dataset(binned, TARGET_CONFIDENCE)

    logger.info(
        "Raw rows=%d | FinalTest=%d | Dropped=%d | Output=%d | Participants=%d",
        len(raw_df),
        len(ft_df),
        dropped_corrupted,
        len(out_df),
        out_df[GROUP_COL].nunique(),
    )
    return out_df


def build_confidence_features(raw_csv_path: Path, output_csv_path: Path) -> pd.DataFrame:
    """Load raw_data.csv, extract keystroke features, and optionally write to CSV."""
    raw_df = pd.read_csv(raw_csv_path)
    out_df = extract_confidence_features(raw_df)

    output_csv_path.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(output_csv_path, index=False)

    sha256 = hashlib.sha256(output_csv_path.read_bytes()).hexdigest()
    logger.info("Saved %s | SHA256=%s", output_csv_path, sha256)
    return out_df


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Extract keystroke features from raw_data.csv")
    parser.add_argument(
        "--raw",
        type=Path,
        default=FILES[TARGET_CONFIDENCE],
        help="Path to raw_data.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=FILES[TARGET_CONFIDENCE].parent / "confidence_typing_features.csv",
        help="Path to optional output features CSV",
    )
    args = parser.parse_args()
    build_confidence_features(args.raw, args.output)


if __name__ == "__main__":
    main()
