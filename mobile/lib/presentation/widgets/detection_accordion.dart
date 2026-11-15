import 'package:flutter/material.dart';
import '../../core/constants/app_colors.dart';
import '../../data/models/analysis_model.dart';

class DetectionAccordionItem extends StatefulWidget {
  final ExplainabilityFactorModel factor;
  final int index;

  const DetectionAccordionItem({
    super.key,
    required this.factor,
    required this.index,
  });

  @override
  State<DetectionAccordionItem> createState() => _DetectionAccordionItemState();
}

class _DetectionAccordionItemState extends State<DetectionAccordionItem> {
  bool _isExpanded = false;

  Color _getImpactColor(String impact) {
    final lower = impact.toLowerCase();
    if (lower.contains('crit') || lower.contains('high') || lower == 'high') {
      return AppColors.crimsonAlert;
    } else if (lower.contains('med') || lower == 'medium') {
      return AppColors.amberAlert;
    } else if (lower.contains('low')) {
      return AppColors.electricBlue;
    }
    return AppColors.cyberGreen;
  }

  IconData _getFactorIcon(String factor) {
    final lower = factor.toLowerCase();
    if (lower.contains('bank') || lower.contains('impersonat')) {
      return Icons.account_balance_outlined;
    } else if (lower.contains('otp') || lower.contains('passcode')) {
      return Icons.pin_outlined;
    } else if (lower.contains('phone') || lower.contains('call') || lower.contains('sms')) {
      return Icons.phone_callback_outlined;
    } else if (lower.contains('urgency') || lower.contains('time') || lower.contains('immediate')) {
      return Icons.timer_outlined;
    } else if (lower.contains('url') || lower.contains('link') || lower.contains('domain')) {
      return Icons.link_off_outlined;
    } else if (lower.contains('payment') || lower.contains('money') || lower.contains('upi')) {
      return Icons.payments_outlined;
    }
    return Icons.warning_amber_rounded;
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final impactColor = _getImpactColor(widget.factor.impact);

    return Container(
      margin: const EdgeInsets.only(bottom: 10),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: _isExpanded
              ? impactColor.withOpacity(0.5)
              : (isDark ? AppColors.darkBorder : AppColors.lightBorder),
        ),
      ),
      child: Column(
        children: [
          InkWell(
            onTap: () {
              setState(() {
                _isExpanded = !_isExpanded;
              });
            },
            borderRadius: BorderRadius.circular(16),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
              child: Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: impactColor.withOpacity(0.12),
                      shape: BoxShape.circle,
                    ),
                    child: Icon(
                      _getFactorIcon(widget.factor.factor),
                      size: 18,
                      color: impactColor,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      widget.factor.factor,
                      style: TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                        color: isDark ? AppColors.darkTextPrimary : AppColors.lightTextPrimary,
                      ),
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                    margin: const EdgeInsets.only(right: 8),
                    decoration: BoxDecoration(
                      color: impactColor.withOpacity(0.15),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(
                        color: impactColor.withOpacity(0.4),
                      ),
                    ),
                    child: Text(
                      widget.factor.impact.toUpperCase(),
                      style: TextStyle(
                        fontSize: 10,
                        fontWeight: FontWeight.w700,
                        color: impactColor,
                      ),
                    ),
                  ),
                  AnimatedRotation(
                    turns: _isExpanded ? 0.5 : 0.0,
                    duration: const Duration(milliseconds: 200),
                    child: Icon(
                      Icons.keyboard_arrow_down_rounded,
                      color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                    ),
                  ),
                ],
              ),
            ),
          ),
          if (_isExpanded)
            Container(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 14),
              alignment: Alignment.centerLeft,
              child: Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: isDark
                      ? AppColors.darkCardHover
                      : AppColors.lightBackground.withOpacity(0.7),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Text(
                  widget.factor.description.isNotEmpty
                      ? widget.factor.description
                      : 'Automated threat heuristics flagged this signature due to high correlation with known fraud campaigns in this domain.',
                  style: TextStyle(
                    fontSize: 13,
                    height: 1.45,
                    color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class DetectionAccordionList extends StatelessWidget {
  final List<ExplainabilityFactorModel> factors;

  const DetectionAccordionList({
    super.key,
    required this.factors,
  });

  @override
  Widget build(BuildContext context) {
    if (factors.isEmpty) {
      return Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: AppColors.cyberGreen.withOpacity(0.08),
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: AppColors.cyberGreen.withOpacity(0.3)),
        ),
        child: const Row(
          children: [
            Icon(Icons.check_circle_outline, color: AppColors.cyberGreen),
            SizedBox(width: 12),
            Expanded(
              child: Text(
                'No malicious markers or social engineering tactics were identified.',
                style: TextStyle(color: AppColors.cyberGreen, fontSize: 13),
              ),
            ),
          ],
        ),
      );
    }

    return Column(
      children: List.generate(
        factors.length,
        (i) => DetectionAccordionItem(factor: factors[i], index: i),
      ),
    );
  }
}
