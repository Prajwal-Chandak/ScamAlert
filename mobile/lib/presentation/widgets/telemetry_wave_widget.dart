import 'dart:math' as math;
import 'package:flutter/material.dart';
import '../../core/constants/app_colors.dart';

class TelemetryWaveWidget extends StatefulWidget {
  final String title;
  final String subtitle;
  final bool isLive;

  const TelemetryWaveWidget({
    super.key,
    this.title = 'AI Analysis Summary',
    this.subtitle = 'Real-time NLP & pgvector correlation engine',
    this.isLive = true,
  });

  @override
  State<TelemetryWaveWidget> createState() => _TelemetryWaveWidgetState();
}

class _TelemetryWaveWidgetState extends State<TelemetryWaveWidget>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1800),
    )..repeat();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
        ),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(isDark ? 0.25 : 0.05),
            blurRadius: 16,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Row(
                children: [
                  Container(
                    width: 8,
                    height: 8,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: widget.isLive ? AppColors.cyberGreen : AppColors.amberAlert,
                      boxShadow: [
                        BoxShadow(
                          color: (widget.isLive ? AppColors.cyberGreen : AppColors.amberAlert)
                              .withOpacity(0.6),
                          blurRadius: 6,
                          spreadRadius: 2,
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(width: 8),
                  Text(
                    widget.title.toUpperCase(),
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w700,
                      letterSpacing: 1.1,
                      color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                    ),
                  ),
                ],
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                decoration: BoxDecoration(
                  color: AppColors.cyberGreen.withOpacity(0.12),
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(
                    color: AppColors.cyberGreen.withOpacity(0.3),
                  ),
                ),
                child: const Text(
                  'ENGINE v2.4 ACTIVE',
                  style: TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.w600,
                    color: AppColors.cyberGreen,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          AnimatedBuilder(
            animation: _controller,
            builder: (context, child) {
              return SizedBox(
                height: 48,
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  crossAxisAlignment: CrossAxisAlignment.end,
                  children: List.generate(28, (index) {
                    final normalized = index / 28;
                    final wave1 = math.sin((_controller.value * 2 * math.pi) + (normalized * 4 * math.pi));
                    final wave2 = math.cos((_controller.value * 2 * math.pi) - (normalized * 2 * math.pi));
                    final heightFactor = ((wave1 + wave2 + 2) / 4).clamp(0.15, 1.0);

                    // Alternate cyan and cyber green gradient
                    final color = Color.lerp(
                      AppColors.electricBlue,
                      AppColors.cyberGreen,
                      normalized,
                    )!;

                    return Container(
                      width: 4,
                      height: 48 * heightFactor,
                      decoration: BoxDecoration(
                        color: color.withOpacity(0.85),
                        borderRadius: BorderRadius.circular(4),
                        boxShadow: [
                          BoxShadow(
                            color: color.withOpacity(0.3),
                            blurRadius: 4,
                          ),
                        ],
                      ),
                    );
                  }),
                ),
              );
            },
          ),
          const SizedBox(height: 12),
          Text(
            widget.subtitle,
            style: TextStyle(
              fontSize: 12,
              color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
            ),
          ),
        ],
      ),
    );
  }
}
