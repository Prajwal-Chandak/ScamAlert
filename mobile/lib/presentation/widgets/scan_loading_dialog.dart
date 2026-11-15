import 'dart:async';
import 'package:flutter/material.dart';
import '../../core/constants/app_colors.dart';

class ScanLoadingDialog extends StatefulWidget {
  final String scanningType;

  const ScanLoadingDialog({
    super.key,
    required this.scanningType,
  });

  static Future<void> show(BuildContext context, {required String scanningType}) {
    return showDialog(
      context: context,
      barrierDismissible: false,
      builder: (_) => ScanLoadingDialog(scanningType: scanningType),
    );
  }

  static void hide(BuildContext context) {
    Navigator.of(context, rootNavigator: true).pop();
  }

  @override
  State<ScanLoadingDialog> createState() => _ScanLoadingDialogState();
}

class _ScanLoadingDialogState extends State<ScanLoadingDialog>
    with SingleTickerProviderStateMixin {
  late AnimationController _animController;
  int _currentStepIndex = 0;
  Timer? _stepTimer;

  final List<String> _steps = [
    'Initializing Neural Telemetry...',
    'Extracting Indicators of Compromise (IOCs)...',
    'Executing MiniLM-L6-v2 Embeddings...',
    'Querying pgvector Semantic Similarity Index...',
    'Evaluating Scikit-Learn Multiclass Classifier...',
    'Checking Google Safe Browsing & URLhaus Threat DB...',
    'Synthesizing Explainable Risk Factors...',
  ];

  @override
  void initState() {
    super.initState();
    _animController = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 2),
    )..repeat();

    _stepTimer = Timer.periodic(const Duration(milliseconds: 650), (timer) {
      if (mounted) {
        setState(() {
          _currentStepIndex = (_currentStepIndex + 1) % _steps.length;
        });
      }
    });
  }

  @override
  void dispose() {
    _stepTimer?.cancel();
    _animController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return PopScope(
      canPop: false,
      child: Dialog(
        backgroundColor: Colors.transparent,
        elevation: 0,
        child: Container(
          padding: const EdgeInsets.all(28),
          decoration: BoxDecoration(
            color: isDark ? AppColors.darkCard : Colors.white,
            borderRadius: BorderRadius.circular(28),
            border: Border.all(
              color: AppColors.cyberGreen.withOpacity(0.4),
              width: 1.5,
            ),
            boxShadow: [
              BoxShadow(
                color: AppColors.cyberGreen.withOpacity(0.18),
                blurRadius: 30,
                spreadRadius: 4,
              ),
            ],
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              // Radar pulse animation
              SizedBox(
                width: 110,
                height: 110,
                child: Stack(
                  alignment: Alignment.center,
                  children: [
                    AnimatedBuilder(
                      animation: _animController,
                      builder: (context, child) {
                        return Container(
                          width: 60 + (_animController.value * 50),
                          height: 60 + (_animController.value * 50),
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(
                              color: AppColors.cyberGreen.withOpacity(
                                (1.0 - _animController.value).clamp(0.0, 1.0),
                              ),
                              width: 2,
                            ),
                          ),
                        );
                      },
                    ),
                    AnimatedBuilder(
                      animation: _animController,
                      builder: (context, child) {
                        final val2 = (_animController.value + 0.5) % 1.0;
                        return Container(
                          width: 60 + (val2 * 50),
                          height: 60 + (val2 * 50),
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(
                              color: AppColors.electricBlue.withOpacity(
                                (1.0 - val2).clamp(0.0, 1.0),
                              ),
                              width: 1.5,
                            ),
                          ),
                        );
                      },
                    ),
                    Container(
                      width: 68,
                      height: 68,
                      decoration: const BoxDecoration(
                        shape: BoxShape.circle,
                        gradient: RadialGradient(
                          colors: [
                            AppColors.cyberGreen,
                            Color(0xFF00B37E),
                          ],
                        ),
                        boxShadow: [
                          BoxShadow(
                            color: AppColors.cyberGreen,
                            blurRadius: 18,
                            spreadRadius: 2,
                          ),
                        ],
                      ),
                      child: const Icon(
                        Icons.shield,
                        size: 34,
                        color: Colors.black,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),
              Text(
                'ANALYZING ${widget.scanningType.toUpperCase()}',
                style: const TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.2,
                ),
              ),
              const SizedBox(height: 10),
              AnimatedSwitcher(
                duration: const Duration(milliseconds: 300),
                child: Text(
                  _steps[_currentStepIndex],
                  key: ValueKey(_currentStepIndex),
                  textAlign: TextAlign.center,
                  style: const TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w500,
                    color: AppColors.electricBlue,
                  ),
                ),
              ),
              const SizedBox(height: 20),
              ClipRRect(
                borderRadius: BorderRadius.circular(10),
                child: const LinearProgressIndicator(
                  minHeight: 4,
                  backgroundColor: Color(0xFF1E293B),
                  valueColor: AlwaysStoppedAnimation<Color>(AppColors.cyberGreen),
                ),
              ),
              const SizedBox(height: 14),
              const Text(
                'Zero-Knowledge Client Verification',
                style: TextStyle(
                  fontSize: 10,
                  color: Colors.grey,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
