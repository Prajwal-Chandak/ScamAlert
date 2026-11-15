import 'package:dio/dio.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../constants/api_endpoints.dart';

class ApiClient {
  static final ApiClient _instance = ApiClient._internal();
  factory ApiClient() => _instance;

  late Dio dio;
  String? _accessToken;
  String? _refreshToken;

  String get baseUrl => ApiEndpoints.baseUrl;
  void setBaseUrl(String url) {
    ApiEndpoints.baseUrl = url;
    dio.options.baseUrl = url;
  }

  ApiClient._internal() {
    dio = Dio(
      BaseOptions(
        baseUrl: ApiEndpoints.baseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 15),
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
      ),
    );

    dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          // Update baseUrl dynamically in case user customized host IP
          options.baseUrl = ApiEndpoints.baseUrl;

          if (_accessToken == null) {
            final prefs = await SharedPreferences.getInstance();
            _accessToken = prefs.getString('access_token');
            _refreshToken = prefs.getString('refresh_token');
          }

          if (_accessToken != null && !options.headers.containsKey('Authorization')) {
            options.headers['Authorization'] = 'Bearer $_accessToken';
          }
          return handler.next(options);
        },
        onError: (DioException error, handler) async {
          // Handle 401 token refresh if refresh token exists
          if (error.response?.statusCode == 401 && _refreshToken != null) {
            final refreshed = await _attemptTokenRefresh();
            if (refreshed) {
              // Retry original request with new token
              final opts = error.requestOptions;
              opts.headers['Authorization'] = 'Bearer $_accessToken';
              try {
                final response = await dio.fetch(opts);
                return handler.resolve(response);
              } catch (e) {
                return handler.next(error);
              }
            }
          }
          return handler.next(error);
        },
      ),
    );
  }

  void setTokens(String? access, String? refresh) async {
    _accessToken = access;
    _refreshToken = refresh;
    final prefs = await SharedPreferences.getInstance();
    if (access != null) {
      await prefs.setString('access_token', access);
    } else {
      await prefs.remove('access_token');
    }
    if (refresh != null) {
      await prefs.setString('refresh_token', refresh);
    } else {
      await prefs.remove('refresh_token');
    }
  }

  Future<void> clearAuth() async {
    _accessToken = null;
    _refreshToken = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('access_token');
    await prefs.remove('refresh_token');
    await prefs.remove('user_profile');
  }

  Future<bool> _attemptTokenRefresh() async {
    try {
      final response = await Dio().post(
        ApiEndpoints.refresh,
        data: {'refresh_token': _refreshToken},
        options: Options(headers: {'Content-Type': 'application/json'}),
      );
      if (response.statusCode == 200 && response.data != null) {
        final newAccess = response.data['access_token'];
        final newRefresh = response.data['refresh_token'] ?? _refreshToken;
        setTokens(newAccess, newRefresh);
        return true;
      }
    } catch (_) {
      await clearAuth();
    }
    return false;
  }
}
