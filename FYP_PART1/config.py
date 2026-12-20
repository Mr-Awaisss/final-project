"""Central configuration for FYP Part 1: Keystroke-Based Behavioral Analysis."""

from pathlib import Path

# Directory layout relative to FYP_PART1/
PROJECT_ROOT = Path(__file__).resolve().parent

DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

MODELS_DIR = PROJECT_ROOT / "models"
CONFIDENCE_MODELS_DIR = MODELS_DIR / "confidence"

OUTPUTS_DIR = PROJECT_ROOT / "outputs"
EDA_OUTPUT_DIR = OUTPUTS_DIR / "eda"
EVAL_OUTPUT_DIR = OUTPUTS_DIR / "evaluation"
COMPARISON_OUTPUT_DIR = OUTPUTS_DIR / "comparison"
REPORTS_OUTPUT_DIR = OUTPUTS_DIR / "reports"

DIAGRAMS_DIR = PROJECT_ROOT / "diagrams"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

# Reproducibility, 80/20 participant holdout split, and 4-fold grouped CV
RANDOM_STATE = 42
TEST_SIZE = 0.20
CV_FOLDS = 4

# Grouping and target column names
GROUP_COL = "participant_id"
TARGET_CONFIDENCE = "confidence_rating"

# The raw keystroke dataset lives in the parent workspace directory
FILES = {
    TARGET_CONFIDENCE: PROJECT_ROOT.parent / "raw_data.csv",
}

# Exact input feature order expected during both training and Flutter inference
FEATURES = {
    TARGET_CONFIDENCE: [
        "response_start_ms",
        "trial_completion_ms_per_keypress",
        "typing_duration_ms_per_keypress",
        "keypresses_per_minute",
        "mean_interkey_ms",
        "median_interkey_ms",
        "max_interkey_ms",
        "std_interkey_ms",
        "backspace_rate",
        "micro_pause_ratio",
        "pause_ratio",
        "mean_pause_ms",
        "post_typing_delay_ms",
    ],
}

# Map raw 1-7 confidence ratings into 3 classes: Low (1-2), Medium (3-5), High (6-7)
CONFIDENCE_BIN_MAP = {1: 0, 2: 0, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2}
LABELS = {
    TARGET_CONFIDENCE: {0: "Low", 1: "Medium", 2: "High"},
}
