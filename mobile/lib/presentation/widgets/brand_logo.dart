import 'package:flutter/material.dart';
import '../../core/constants/app_colors.dart';

/// Official ScamAlert Brand Logo widget combining the Shield + Hexagonal Intelligence Hub.
class BrandLogo extends StatelessWidget {
  final double size;
  final bool showWordmark;
  final String? subtitle;

  const BrandLogo({
    super.key,
    this.size = 44,
    this.showWordmark = true,
    this.subtitle,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          width: size,
          height: size,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(size * 0.25),
            color: AppColors.midnightNavy,
            border: Border.all(
              color: AppColors.intelligenceTeal.withOpacity(0.45),
              width: 1.5,
            ),
            boxShadow: [
              BoxShadow(
                color: AppColors.intelligenceTeal.withOpacity(0.18),
                blurRadius: 12,
                offset: const Offset(0, 3),
              ),
            ],
          ),
          padding: EdgeInsets.all(size * 0.12),
          child: Image.asset(
            'assets/images/scamalert_symbol.png',
            fit: BoxFit.contain,
            errorBuilder: (_, __, ___) => CustomPaint(
              painter: _ShieldHexPainter(),
            ),
          ),
        ),
        if (showWordmark) ...[
          const SizedBox(width: 12),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              RichText(
                text: TextSpan(
                  style: TextStyle(
                    fontSize: size * 0.45,
                    fontWeight: FontWeight.w800,
                    letterSpacing: -0.4,
                    color: isDark ? AppColors.softWhite : AppColors.midnightNavy,
                  ),
                  children: const [
                    TextSpan(text: 'Scam'),
                    TextSpan(
                      text: 'Alert',
                      style: TextStyle(color: AppColors.intelligenceTeal),
                    ),
                  ],
                ),
              ),
              if (subtitle != null)
                Text(
                  subtitle!,
                  style: TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 1.2,
                    color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                  ),
                ),
            ],
          ),
        ],
      ],
    );
  }
}

class _ShieldHexPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = AppColors.intelligenceTeal
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.0;

    final path = Path()
      ..moveTo(size.width * 0.5, size.height * 0.08)
      ..lineTo(size.width * 0.88, size.height * 0.24)
      ..lineTo(size.width * 0.88, size.height * 0.55)
      ..quadraticBezierTo(size.width * 0.88, size.height * 0.82, size.width * 0.5, size.height * 0.94)
      ..quadraticBezierTo(size.width * 0.12, size.height * 0.82, size.width * 0.12, size.height * 0.55)
      ..lineTo(size.width * 0.12, size.height * 0.24)
      ..close();

    canvas.drawPath(path, paint);

    final corePaint = Paint()
      ..color = AppColors.cyberGreen
      ..style = PaintingStyle.fill;
    canvas.drawCircle(Offset(size.width * 0.5, size.height * 0.52), size.width * 0.12, corePaint);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
