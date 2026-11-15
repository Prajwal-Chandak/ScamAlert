import 'package:flutter/material.dart';
import '../../core/constants/app_colors.dart';

class RiskGaugeCard extends StatelessWidget {
  final int score;
  final bool isMonitoring;
  final ValueChanged<bool>? onToggleMonitoring;
  final String? statusLabel;
  final int threatsBlocked;
  final int earlyAlerts;
  final int riskyAccess;
  final VoidCallback? onScanTap;

  const RiskGaugeCard({
    super.key,
    required this.score,
    this.isMonitoring = true,
    this.onToggleMonitoring,
    this.statusLabel,
    this.threatsBlocked = 0,
    this.earlyAlerts = 0,
    this.riskyAccess = 0,
    this.onScanTap,
  });

  Color get scoreColor {
    if (score >= 80) return AppColors.cyberGreen;
    if (score >= 50) return AppColors.warningAmber;
    return AppColors.dangerRose;
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
          width: 1.2,
        ),
        boxShadow: [
          BoxShadow(
            color: (isDark ? AppColors.cyberGreen : Colors.black).withOpacity(0.04),
            blurRadius: 16,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      padding: const EdgeInsets.all(18),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Top row: Status tag and power toggle
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(
                  color: isMonitoring ? AppColors.cyberGreenDim : AppColors.dangerRoseDim,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(
                    color: (isMonitoring ? AppColors.cyberGreen : AppColors.dangerRose).withOpacity(0.4),
                  ),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Container(
                      width: 6,
                      height: 6,
                      decoration: BoxDecoration(
                        color: isMonitoring ? AppColors.cyberGreen : AppColors.dangerRose,
                        shape: BoxShape.circle,
                      ),
                    ),
                    const SizedBox(width: 6),
                    Text(
                      isMonitoring ? 'Active & Monitoring' : 'Protection Paused',
                      style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w700,
                        color: isMonitoring ? AppColors.cyberGreen : AppColors.dangerRose,
                        letterSpacing: 0.2,
                      ),
                    ),
                  ],
                ),
              ),
              IconButton(
                visualDensity: VisualDensity.compact,
                padding: EdgeInsets.zero,
                icon: Icon(
                  Icons.power_settings_new_rounded,
                  color: isMonitoring ? AppColors.cyberGreen : AppColors.textMuted,
                  size: 22,
                ),
                onPressed: () => onToggleMonitoring?.call(!isMonitoring),
              ),
            ],
          ),

          const SizedBox(height: 16),

          // Main Score & Metric Ring Section
          Row(
            children: [
              // Large Digital Score block (Image 1 style)
              Expanded(
                flex: 5,
                child: Container(
                  padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 16),
                  decoration: BoxDecoration(
                    color: isDark ? const Color(0xFF0A1220) : const Color(0xFFF1F5F9),
                    borderRadius: BorderRadius.circular(16),
                    border: Border.all(
                      color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
                    ),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            'Security Score',
                            style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w600,
                              color: isDark ? AppColors.textMuted : AppColors.textDarkMuted,
                            ),
                          ),
                          Icon(Icons.arrow_outward_rounded, size: 14, color: scoreColor),
                        ],
                      ),
                      const SizedBox(height: 6),
                      Text(
                        '$score',
                        style: TextStyle(
                          fontSize: 48,
                          fontWeight: FontWeight.w900,
                          color: scoreColor,
                          height: 1.0,
                          letterSpacing: -1,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        score >= 80 ? 'Optimal Protection' : 'Threats Detected',
                        style: TextStyle(
                          fontSize: 10,
                          fontWeight: FontWeight.w600,
                          color: scoreColor.withOpacity(0.9),
                        ),
                      ),
                    ],
                  ),
                ),
              ),

              const SizedBox(width: 12),

              // Mini Circular Telemetry Bubbles (Image 1 style: Threats, Alerts, Risky)
              Expanded(
                flex: 4,
                child: Column(
                  children: [
                    _buildStatPill('0', 'Threats Blocked', AppColors.cyberGreen, isDark),
                    const SizedBox(height: 8),
                    _buildStatPill('04', 'Early Alerts', AppColors.electricBlue, isDark),
                    const SizedBox(height: 8),
                    _buildStatPill('03', 'Risky Access', AppColors.warningAmber, isDark),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStatPill(String count, String label, Color accent, bool isDark) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
      decoration: BoxDecoration(
        color: isDark ? const Color(0xFF0C1424) : const Color(0xFFF8FAFC),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
        ),
      ),
      child: Row(
        children: [
          Container(
            width: 22,
            height: 22,
            decoration: BoxDecoration(
              color: accent.withOpacity(0.15),
              shape: BoxShape.circle,
            ),
            alignment: Alignment.center,
            child: Text(
              count,
              style: TextStyle(
                color: accent,
                fontWeight: FontWeight.w800,
                fontSize: 10,
              ),
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              label,
              style: TextStyle(
                fontSize: 10,
                fontWeight: FontWeight.w600,
                color: isDark ? AppColors.textLight : AppColors.textDark,
              ),
              overflow: TextOverflow.ellipsis,
            ),
          ),
        ],
      ),
    );
  }
}
