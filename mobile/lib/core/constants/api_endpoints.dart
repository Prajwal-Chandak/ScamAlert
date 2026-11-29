/// Centralized backend API endpoint definitions connecting to FastAPI backend
class ApiEndpoints {
  // Uses --dart-define=API_BASE_URL=https://... in production APK builds,
  // or defaults to Android emulator host loopback alias for local testing.
  static const String defaultBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000/api/v1',
  );

  // Dynamic base url (can be overridden in settings for LAN physical devices)
  static String baseUrl = defaultBaseUrl;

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
