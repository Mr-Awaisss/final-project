..\.venv\Scripts\python.exe main.py 


# Keystroke Feature Calculation Guide

This document explains how every feature in the Keystroke-Based AI Behavioral Analysis project is calculated in both:
1. **Python ML Pipeline** ([FYP_PART1/src/preprocessing/raw_to_features.py](FYP_PART1/src/preprocessing/raw_to_features.py)) — extracts features from [raw_data.csv](raw_data.csv).
2. **Flutter Mobile App** ([flutter_app/lib/services/feature_extraction_service.dart](flutter_app/lib/services/feature_extraction_service.dart) & [flutter_app/lib/services/keystroke_capture_service.dart](flutter_app/lib/services/keystroke_capture_service.dart)) — extracts features in real time during an assessment.

---

## 1. Pre-Processing & Keystroke Stream Preparation

### In Python (`raw_data.csv` → ML Pipeline)
1. **Phase Filtering**: Only `Phase == "FinalTest"` rows are used (`4,887` rows), because `Practice1`–`Practice3` do not record `Confidence`.
2. **Submission Key Removal**: If the final key in `Response.key` is `'return'`, that key and its timestamp in `Key.rt` are stripped so typing metrics reflect answer composition rather than final submission.
3. **Integrity Check**: Any trial with a negative inter-keystroke interval (`np.diff(rts_ms) < 0`) is rejected as corrupted (`1` trial dropped: `P009`, `QuestionID=5`), leaving **`4,886` valid trials** across **`103` participants**.
4. **Unit Conversion**: `Key.rt`, `FirstKeyLatency`, and `TrialCompletionTime` are converted from seconds to milliseconds (`* 1000.0`).
5. **Inter-Keystroke Intervals (`interkey_ms`)**: Computed as `np.diff(rts_ms)` (differences between consecutive composition keystrokes; `keypress_count - 1` intervals).

### In Flutter (`KeystrokeCaptureService` → `FeatureExtractionService`)
1. **Question Display (`questionDisplayMs`)**: Recorded when the question appears on screen.
2. **Text-Changing Edits (`edits`)**: Every `TextEditingValue` transition where `charsInserted > 0 || charsDeleted > 0` is recorded with its timestamp (`nowMs`).
   - `_firstTypingMs` is set on the first edit.
   - `_lastEditMs` is updated on every edit.
   - `gaps` (`intervalSincePreviousEditMs`) is `nowMs - previousEditMs` for every edit after the first.
3. **Submission (`submissionMs`)**: Recorded when the user submits the answer.

---

## 2. Feature Formulas (All 11 Model Inputs)

| # | Feature Name | Python Calculation (`raw_data.csv`) | Flutter Calculation (`FeatureExtractionService`) | Edge Cases & Rounding |
|---|---|---|---|---|
| 1 | `response_start_ms` | `FirstKeyLatency * 1000.0` | `max(0, firstTypingMs - questionDisplayMs)` | Rounded to 3 decimals (Python); int ms (Flutter). |
| 2 | `trial_completion_ms` | `TrialCompletionTime * 1000.0` | `max(0, submissionMs - questionDisplayMs)` | Includes time until submission/`'return'`. |
| 3 | `typing_duration_ms` | `rts_ms[-1] - rts_ms[0]` (if `keypress_count > 1`, else `0.0`) | `max(0, lastEditMs - firstTypingMs)` | `0` for single-key/single-edit responses. |
| 4 | `keypress_count` | `len(keys)` (excluding trailing `'return'`) | `edits.length` (count of text-changing updates) | Always `>= 1` in valid trials. |
| 5 | `keypresses_per_minute` | `(keypress_count - 1) / (typing_duration_ms / 60000.0)` | `gaps.length * 60000 / typing_duration_ms` | `NaN` / `null` if `keypress_count == 1` or `typing_duration_ms <= 0`; rounded to 6 decimals. |
| 6 | `mean_interkey_ms` | `mean(interkey_ms)` | `mean(gaps)` | `NaN` / `null` if no intervals (`keypress_count == 1`); rounded to 3 decimals. |
| 7 | `std_interkey_ms` | `std(interkey_ms, ddof=0)` (population SD) | `sqrt(sum((g - mean)^2) / gaps.length)` (population SD) | `NaN` / `null` if no intervals; rounded to 3 decimals. |
| 8 | `backspace_count` | Count of keys equal to `'backspace'` | Count of deletion-only edits (`charsDeleted > 0 && charsInserted == 0`) | `0` if no deletions occurred. |
| 9 | `backspace_rate` | `backspace_count / keypress_count` | `backspace_count / keypress_count` | `0.0` if `keypress_count == 0`; rounded to 6 decimals. |
| 10 | `pause_count` | Count of `interkey_ms >= 1000.0` | Count of `gaps >= 1000` | Threshold is `1000 ms` (1 second). |
| 11 | `mean_pause_ms` | `mean(pauses)` where `pauses = interkey_ms[interkey_ms >= 1000.0]` | `mean(pauses)` where `pauses = gaps[gaps >= 1000]` | `0.0` when `pause_count == 0`; rounded to 3 decimals. |

---

## 3. Metadata & Target Column

- **`participant_id`**:
  - **Python**: Sorted unique `UserID` values in `FinalTest` mapped deterministically to `P001`–`P103` (used only for group-aware train/test splitting, never as a model input).
  - **Flutter**: Anonymous participant ID (`anonymousParticipantId`).
- **`question_id`**: Integer `QuestionID` (metadata only, excluded from model inputs).
- **`confidence_rating`** *(target label in Python training/evaluation only)*:
  - Raw `Confidence` (`1`–`7`) is binned into 3 classes:
    - `0` (**Low**): ratings `1, 2`
    - `1` (**Medium**): ratings `3, 4, 5`
    - `2` (**High**): ratings `6, 7`

---

## 4. Handling Missing Values & Scaling (Zero Data Leakage)

Single-key responses (`keypress_count == 1`) have no inter-key intervals, so `keypresses_per_minute`, `mean_interkey_ms`, and `std_interkey_ms` are intentionally left as `NaN` (`null` in Flutter). Inside the `scikit-learn` pipeline ([FYP_PART1/src/preprocessing/feature_engineering.py](FYP_PART1/src/preprocessing/feature_engineering.py)), `SimpleImputer(strategy="median")` and `RobustScaler()` are fit **only on the training fold** and then applied to validation/test/inference records.
