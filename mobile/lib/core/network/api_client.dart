import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../constants/api_endpoints.dart';

class ApiClient {
  static final ApiClient _instance = ApiClient._internal();
  factory ApiClient() => _instance;

  late Dio dio;
  String? _accessToken;
  String? _refreshToken;
  bool _loadedCustomBaseUrl = false;

  String get baseUrl => ApiEndpoints.baseUrl;

  Future<void> setBaseUrl(String url) async {
    final normalized = url.trim().replaceAll(RegExp(r'/+$'), '');
    ApiEndpoints.baseUrl = normalized;
    dio.options.baseUrl = normalized;
    try {
      final prefs = await SharedPreferences.getInstance();
      if (normalized.isEmpty) {
        await prefs.remove('custom_api_base_url');
      } else {
        await prefs.setString('custom_api_base_url', normalized);
      }
    } catch (_) {}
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
          try {
            final prefs = await SharedPreferences.getInstance();
            if (!_loadedCustomBaseUrl) {
              _loadedCustomBaseUrl = true;
              final savedUrl = prefs.getString('custom_api_base_url');
              if (savedUrl != null && savedUrl.trim().isNotEmpty) {
                if (kDebugMode || savedUrl.trim().startsWith('https://')) {
                  ApiEndpoints.baseUrl = savedUrl.trim();
                }
              }
            }
            if (_accessToken == null) {
              _accessToken = prefs.getString('access_token');
              _refreshToken = prefs.getString('refresh_token');
            }
          } catch (_) {}

          final activeBaseUrl = ApiEndpoints.baseUrl.trim();
          if (activeBaseUrl.isEmpty) {
            return handler.reject(
              DioException(
                requestOptions: options,
                type: DioExceptionType.badResponse,
                error: 'No production HTTPS backend URL is configured.',
                message:
                    'Backend HTTPS URL is not configured. Open Server Settings and set your deployed HTTPS FastAPI /api/v1 URL (or pass --dart-define=API_BASE_URL=https://... during release build).',
              ),
            );
          }

          options.baseUrl = activeBaseUrl;
          if (_accessToken != null && !options.headers.containsKey('Authorization')) {
            options.headers['Authorization'] = 'Bearer $_accessToken';
          }
          return handler.next(options);
        },
        onError: (DioException error, handler) async {
          if (error.response?.statusCode == 401 && _refreshToken != null) {
            final refreshed = await _attemptTokenRefresh();
            if (refreshed) {
              final opts = error.requestOptions;
              opts.headers['Authorization'] = 'Bearer $_accessToken';
              try {
                final response = await dio.fetch(opts);
                return handler.resolve(response);
              } catch (_) {
                return handler.next(error);
              }
            }
          }
          return handler.next(error);
        },
      ),
    );
  }

  Future<void> setTokens(String? access, String? refresh) async {
    _accessToken = access;
    _refreshToken = refresh;
    try {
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
    } catch (_) {}
  }

  Future<void> clearAuth() async {
    _accessToken = null;
    _refreshToken = null;
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove('access_token');
      await prefs.remove('refresh_token');
      await prefs.remove('user_profile');
    } catch (_) {}
  }

  Future<bool> _attemptTokenRefresh() async {
    try {
      final response = await Dio().post(
        ApiEndpoints.refresh,
        data: {'refresh_token': _refreshToken},
      );
      if (response.statusCode == 200) {
        await setTokens(response.data['access_token'], response.data['refresh_token']);
        return true;
      }
    } catch (_) {}
    return false;
  }
}
