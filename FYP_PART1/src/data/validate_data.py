import numpy as np
from config import FEATURES, GROUP_COL, LABELS

# Timing metrics are undefined (NaN) when a user only presses a single key
TIMING = [
    "keypresses_per_minute",
    "mean_interkey_ms",
    "median_interkey_ms",
    "max_interkey_ms",
    "std_interkey_ms",
]


def validate_inputs(data, target):
    """Validate feature types, ranges, and missingness rules; return float DataFrame."""
    x = data[FEATURES[target]].astype(float)
    allowed = x.columns.intersection(TIMING)
    # Disallow NaNs anywhere except in timing columns for single-key (typing_duration_ms_per_keypress == 0) rows
    if x.drop(columns=allowed).isna().any().any() or x.loc[x["typing_duration_ms_per_keypress"] > 0, allowed].isna().any().any():
        raise ValueError("Missing typing measurements")
    # Typing counts, durations, and rates cannot be infinite or negative
    if np.isinf(x).any().any() or (x < 0).any().any():
        raise ValueError("Invalid typing measurements")
    return x


def validate_dataset(data, target):
    """Validate participant IDs, target labels, and all input features for a dataset."""
    if data[GROUP_COL].isna().any() or not data[target].isin(LABELS[target]).all():
        raise ValueError("Invalid participant or target")
    validate_inputs(data, target)
