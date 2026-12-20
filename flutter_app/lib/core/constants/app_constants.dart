/// Application-wide constants and ML feature schema definitions.
class AppConstants {
  AppConstants._();

  static const String appName = 'Keystroke Behavioral AI';
  static const String appSubtitle =
      'Keystroke-Based Behavioral Analysis for Confidence Research';
  static const String appVersion = '1.0.0-part2a';

  static const List<String> confidenceFeatures = [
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
  ];
  static const List<String> mlRawInputFeatures = confidenceFeatures;

  static const int pauseThreshold500ms = 500;
  static const int pauseThreshold1sMs = 1000;
  static const int pauseThreshold2sMs = 2000;
  static const int bulkDeleteMinChars = 3;
  static const int pasteMinChars = 4;

  static const String privacyNotice =
      'This research application records typing timing and editing metrics '
      '(typing speed, pauses, backspaces, and response latency) along with your '
      'submitted responses in your authenticated Firebase account. CSV/JSON ML '
      'feature exports keep behavioral vectors separated from account identity.';
}
