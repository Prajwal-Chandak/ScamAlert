import 'package:flutter/foundation.dart';

/// Centralized backend API endpoint definitions connecting to FastAPI backend.
class ApiEndpoints {
  // In release APKs, pass --dart-define=API_BASE_URL=https://<your-backend>/api/v1.
  // Localhost / emulator defaults are strictly confined to kDebugMode so release APKs
  // never ship embedded development addresses.
  static const String _compiledApiBaseUrl = String.fromEnvironment('API_BASE_URL');

  static String get defaultBaseUrl {
    if (_compiledApiBaseUrl.isNotEmpty) {
      return _compiledApiBaseUrl;
    }
    if (kDebugMode) {
      return const String.fromEnvironment(
        'DEV_API_BASE_URL',
        defaultValue: 'http://10.0.2.2:8000/api/v1',
      );
    }
    return '';
  }

  /// Dynamic base url (can be set in Profile -> Backend API Host Config).
  static String baseUrl = defaultBaseUrl;

  static bool get isConfigured => baseUrl.trim().isNotEmpty;

  // Authentication
  static String get login => '$baseUrl/auth/login';
  static String get register => '$baseUrl/auth/register';
  static String get me => '$baseUrl/auth/me';
  static String get refresh => '$baseUrl/auth/refresh';
  static String get deleteAccount => '$baseUrl/auth/account';

  // Threat Analysis
  static String get analyzeMessage => '$baseUrl/analysis/message';
  static String get analyzeUrl => '$baseUrl/analysis/url';
  static String get analyzePhone => '$baseUrl/analysis/phone';
  static String get analyzeScreenshot => '$baseUrl/analysis/screenshot';
  static String analysisById(String id) => '$baseUrl/analysis/$id';

  // Incident Reports
  static String get reports => '$baseUrl/reports';
  static String reportById(String id) => '$baseUrl/reports/$id';
  static String reportFeedback(String id) => '$baseUrl/reports/$id/feedback';

  // Coordinated Campaigns & Graph
  static String get campaigns => '$baseUrl/campaigns';
  static String campaignById(String id) => '$baseUrl/campaigns/$id';
  static String campaignGraph(String id) => '$baseUrl/campaigns/$id/graph';

  // Early Warnings & Push Notifications
  static String get alerts => '$baseUrl/alerts';
  static String get notifications => '$baseUrl/alerts/notifications';
  static String get registerDevice => '$baseUrl/alerts/devices';
  static String markNotificationRead(String id) => '$baseUrl/notifications/$id/read';

  // User Profile & Preferences
  static String get userProfile => '$baseUrl/users/profile';
  static String get userPreferences => '$baseUrl/users/preferences';
}
