import 'package:dio/dio.dart';
import '../../core/constants/api_endpoints.dart';
import '../../core/network/api_client.dart';
import '../models/alert_model.dart';
import '../models/campaign_model.dart';

class AlertRepository {
  final ApiClient _client = ApiClient();

  Future<List<AlertModel>> getAlerts({String? targetRegion, bool activeOnly = true}) async {
    try {
      final params = <String, dynamic>{
        'active_only': activeOnly,
      };
      if (targetRegion != null && targetRegion != 'All') {
        params['target_region'] = targetRegion;
      }

      final response = await _client.dio.get(
        ApiEndpoints.alerts,
        queryParameters: params,
      );

      final items = response.data['items'] as List? ?? [];
      return items.map((i) => AlertModel.fromJson(Map<String, dynamic>.from(i))).toList();
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Failed to load early warning alerts.';
      throw Exception(detail);
    }
  }

  Future<List<NotificationModel>> getNotifications() async {
    try {
      final response = await _client.dio.get(ApiEndpoints.notifications);
      final items = response.data['items'] as List? ?? [];
      return items.map((i) => NotificationModel.fromJson(Map<String, dynamic>.from(i))).toList();
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Failed to fetch in-app notifications.';
      throw Exception(detail);
    }
  }

  Future<void> markNotificationRead(String id) async {
    try {
      await _client.dio.patch(ApiEndpoints.markNotificationRead(id));
    } on DioException catch (e) {
      throw Exception(e.response?.data?['detail'] ?? 'Failed to mark notification as read');
    }
  }

  Future<List<CampaignModel>> getCampaigns({String? status}) async {
    try {
      final params = <String, dynamic>{};
      if (status != null) params['status'] = status;

      final response = await _client.dio.get(
        ApiEndpoints.campaigns,
        queryParameters: params,
      );

      final items = response.data['items'] as List? ?? [];
      return items.map((i) => CampaignModel.fromJson(Map<String, dynamic>.from(i))).toList();
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Failed to load campaign syndicates.';
      throw Exception(detail);
    }
  }

  Future<void> registerDeviceToken(String fcmToken, {String platform = 'android'}) async {
    try {
      await _client.dio.post(
        ApiEndpoints.registerDevice,
        data: {
          'fcm_token': fcmToken,
          'device_type': platform,
        },
      );
    } on DioException catch (e) {
      throw Exception(e.response?.data?['detail'] ?? e.message ?? 'Device token registration failed.');
    }
  }
}
