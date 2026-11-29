import 'package:dio/dio.dart';
import '../../core/constants/api_endpoints.dart';
import '../../core/network/api_client.dart';
import '../models/user_model.dart';

class AuthRepository {
  final ApiClient _client = ApiClient();

  Future<Map<String, dynamic>> login(String email, String password) async {
    try {
      final response = await _client.dio.post(
        ApiEndpoints.login,
        data: {
          'email': email.trim(),
          'password': password,
        },
      );

      final data = response.data;
      final accessToken = data['access_token'];
      final refreshToken = data['refresh_token'];
      final user = UserModel.fromJson(data['user']);

      _client.setTokens(accessToken, refreshToken);
      return {'user': user, 'token': accessToken};
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Login failed. Please verify credentials.';
      throw Exception(detail);
    }
  }

  Future<Map<String, dynamic>> register(String fullName, String email, String password) async {
    try {
      final response = await _client.dio.post(
        ApiEndpoints.register,
        data: {
          'full_name': fullName.trim(),
          'email': email.trim(),
          'password': password,
        },
      );

      final data = response.data;
      if (data is Map && data['access_token'] != null) {
        final accessToken = data['access_token'];
        final refreshToken = data['refresh_token'];
        final user = UserModel.fromJson(data['user']);
        await _client.setTokens(accessToken, refreshToken);
        return {'user': user, 'token': accessToken};
      }
      // Backend /auth/register returns UserOut (201); automatically sign in to issue JWT tokens.
      return await login(email, password);
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Registration failed.';
      throw Exception(detail);
    }
  }

  Future<UserModel> getCurrentUser() async {
    try {
      final response = await _client.dio.get(ApiEndpoints.me);
      return UserModel.fromJson(response.data);
    } on DioException catch (e) {
      throw Exception(e.response?.data?['detail'] ?? 'Session expired');
    }
  }

  Future<void> deleteAccount() async {
    try {
      await _client.dio.delete(ApiEndpoints.deleteAccount);
      await _client.clearAuth();
    } on DioException catch (e) {
      throw Exception(e.response?.data?['detail'] ?? 'Failed to delete account');
    }
  }

  Future<void> logout() async {
    await _client.clearAuth();
  }
}
