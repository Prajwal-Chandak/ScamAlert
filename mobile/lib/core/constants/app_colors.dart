import 'package:flutter/material.dart';

/// Premium cybersecurity color palette aligned with ScamAlert visual identity
/// inspired by modern threat intelligence and SOC monitoring dashboards.
class AppColors {
  // Dark Theme Palette (Obsidian & Electric Accents)
  static const Color darkBg = Color(0xFF070B14);
  static const Color darkSurface = Color(0xFF0F172A);
  static const Color darkCard = Color(0xFF131D31);
  static const Color darkCardHover = Color(0xFF1E293B);
  static const Color darkBorder = Color(0xFF1E293B);

  // Light Theme Palette
  static const Color lightBg = Color(0xFFF8FAFC);
  static const Color lightSurface = Color(0xFFFFFFFF);
  static const Color lightCard = Color(0xFFF1F5F9);
  static const Color lightBorder = Color(0xFFE2E8F0);

  // Cyber Accents
  static const Color cyberGreen = Color(0xFF00E5A3); // Neon Emerald for verified / safe / action
  static const Color cyberGreenDim = Color(0x2200E5A3);
  static const Color electricBlue = Color(0xFF38BDF8); // Primary intelligence cyan
  static const Color electricBlueDim = Color(0x2238BDF8);
  static const Color warningAmber = Color(0xFFF59E0B); // Suspicious / Caution
  static const Color warningAmberDim = Color(0x22F59E0B);
  static const Color dangerRose = Color(0xFFEF4444); // Critical threat / Phishing
  static const Color dangerRoseDim = Color(0x22EF4444);
  static const Color purpleApk = Color(0xFFA855F7); // Malicious APK indicator

  // Text Colors
  static const Color textLight = Color(0xFFF8FAFC);
  static const Color textMuted = Color(0xFF94A3B8);
  static const Color textDark = Color(0xFF0F172A);
  static const Color textDarkMuted = Color(0xFF64748B);

  // Compatibility Aliases for Cyber Dashboard UI
  static const Color midnightNavy = Color(0xFF0B1220);
  static const Color intelligenceTeal = Color(0xFF14B8A6);
  static const Color brandBlue = Color(0xFF2563EB);
  static const Color softWhite = Color(0xFFF8FAFC);
  static const Color darkBackground = darkBg;
  static const Color lightBackground = lightBg;
  static const Color darkTextPrimary = textLight;
  static const Color darkTextSecondary = textMuted;
  static const Color lightTextPrimary = textDark;
  static const Color lightTextSecondary = textDarkMuted;
  static const Color crimsonAlert = dangerRose;
  static const Color amberAlert = warningAmber;

  // Gradients
  static const LinearGradient primaryGradient = LinearGradient(
    colors: [Color(0xFF00E5A3), Color(0xFF38BDF8)],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static const LinearGradient threatGradient = LinearGradient(
    colors: [Color(0xFFEF4444), Color(0xFFF59E0B)],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static const LinearGradient cardDarkGradient = LinearGradient(
    colors: [Color(0xFF0F172A), Color(0xFF131D31)],
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
  );
}
