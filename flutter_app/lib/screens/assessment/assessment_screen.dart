import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../models/behavioral_features.dart';
import '../../providers/assessment_provider.dart';
import '../../widgets/answer_input.dart';
import '../../widgets/progress_indicator.dart';
import '../../widgets/question_card.dart';

class AssessmentScreen extends StatefulWidget {
  const AssessmentScreen({super.key});

  @override
  State<AssessmentScreen> createState() => _AssessmentScreenState();
}

class _AssessmentScreenState extends State<AssessmentScreen> {
  late TextEditingController _answerController;
  bool _isSubmitting = false;

  @override
  void initState() {
    super.initState();
    final initialText =
        context.read<AssessmentProvider>().getAnswerForCurrentQuestion();
    _answerController = TextEditingController(text: initialText);
  }

  @override
  void dispose() {
    _answerController.dispose();
    super.dispose();
  }

  void _syncControllerToCurrentQuestion() {
    final text = context.read<AssessmentProvider>().getAnswerForCurrentQuestion();
    _answerController.value = TextEditingValue(
      text: text,
      selection: TextSelection.collapsed(offset: text.length),
    );
  }

  Future<void> _submitQuestion() async {
    final text = _answerController.text;
    if (text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please write an answer before submitting.')),
      );
      return;
    }

    setState(() => _isSubmitting = true);
    try {
      final assessment = context.read<AssessmentProvider>();
      final features = await assessment.submitCurrentQuestion(
        finalAnswerText: text,
      );

      if (!mounted) return;
      if (assessment.isLastQuestion) {
        await _showSessionSummaryDialog(features, assessment.sessionRecords.length);
        if (mounted) Navigator.of(context).pop();
      } else {
        assessment.goToNextQuestion(text);
        _syncControllerToCurrentQuestion();
      }
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Failed to submit response: $e')),
      );
    } finally {
      if (mounted) setState(() => _isSubmitting = false);
    }
  }

  Future<void> _showSessionSummaryDialog(BehavioralFeatures last, int totalSaved) {
    return showDialog<void>(
      context: context,
      barrierDismissible: false,
      builder: (ctx) => AlertDialog(
        title: const Text('Assessment Completed'),
        content: Text(
          'Saved $totalSaved responses and behavioral feature vectors to Firebase.\n\n'
          'Last question metrics:\n'
          '• Speed: ${last.toMlInputJson()['keypresses_per_minute'] ?? '—'} keys/min\n'
          '• Mean Observed IKI: ${last.toMlInputJson()['mean_interkey_ms'] ?? '—'} ms\n'
          '• Pause Ratio: ${last.toMlInputJson()['pause_ratio']}\n'
          '• Backspace Ratio: ${last.toMlInputJson()['backspace_rate']}\n\n'
          'You can export ML feature CSV/JSON from the Home Dashboard.',
        ),
        actions: [
          FilledButton(
            onPressed: () => Navigator.of(ctx).pop(),
            child: const Text('Return to Dashboard'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final assessment = context.watch<AssessmentProvider>();

    return Scaffold(
      appBar: AppBar(
        title: Text(
          assessment.selectedTest?.title ?? 'Behavioral Assessment',
        ),
      ),
      body: SafeArea(
        child: Column(
          children: [
            if (assessment.isPreviewMode)
              Container(
                width: double.infinity,
                color: Theme.of(context).colorScheme.tertiaryContainer,
                padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 16),
                child: Text(
                  'ADMIN PREVIEW MODE — Responses and metrics are not saved.',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontWeight: FontWeight.w600,
                    color: Theme.of(context).colorScheme.onTertiaryContainer,
                  ),
                ),
              ),
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    SessionProgressIndicator(
                      currentIndex: assessment.currentIndex,
                      total: assessment.questions.length,
                    ),
                    const SizedBox(height: 16),
                    QuestionCard(question: assessment.currentQuestion),
                    const SizedBox(height: 16),
                    AnswerInput(
                      controller: _answerController,
                      captureService: assessment.currentCapture,
                    ),
                  ],
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 8, 20, 20),
              child: Row(
                children: [
                  if (!assessment.isFirstQuestion)
                    OutlinedButton.icon(
                      onPressed: _isSubmitting
                          ? null
                          : () {
                              assessment.goToPreviousQuestion(_answerController.text);
                              _syncControllerToCurrentQuestion();
                            },
                      icon: const Icon(Icons.arrow_back_rounded),
                      label: const Text('Previous'),
                    ),
                  const Spacer(),
                  if (!assessment.isLastQuestion)
                    OutlinedButton.icon(
                      onPressed: _isSubmitting
                          ? null
                          : () {
                              assessment.goToNextQuestion(_answerController.text);
                              _syncControllerToCurrentQuestion();
                            },
                      icon: const Icon(Icons.skip_next_rounded),
                      label: const Text('Next'),
                    ),
                  const SizedBox(width: 10),
                  FilledButton.icon(
                    onPressed: _isSubmitting ? null : _submitQuestion,
                    icon: const Icon(Icons.check_rounded),
                    label: Text(assessment.isLastQuestion ? 'Submit Final' : 'Submit'),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
