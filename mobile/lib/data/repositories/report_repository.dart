import 'package:dio/dio.dart';
import '../../core/constants/api_endpoints.dart';
import '../../core/network/api_client.dart';
import '../models/report_model.dart';

class ReportRepository {
  final ApiClient _client = ApiClient();

  Future<ReportModel> submitReport({
    required String title,
    required String description,
    required String scamType,
    String urgencyLevel = 'medium',
    double financialLoss = 0.0,
    String? incidentDate,
    bool isAnonymous = false,
    List<Map<String, String>> extractedIndicators = const [],
  }) async {
    try {
      final rawDesc = description.trim();
      final extraIndicators = extractedIndicators
          .map((e) => e['value'] ?? e['raw_value'] ?? '')
          .where((v) => v.trim().isNotEmpty)
          .toList();
      final fullDescription = extraIndicators.isEmpty
          ? rawDesc
          : '$rawDesc\n\nReported Indicators: ${extraIndicators.join(', ')}';

      final payload = {
        'title': title.trim(),
        'description': fullDescription,
        'scam_type': scamType,
        'urgency_level': urgencyLevel,
        'financial_loss': financialLoss,
        'incident_date': incidentDate ?? DateTime.now().toIso8601String().split('T').first,
        'is_anonymous': isAnonymous,
      };

      final response = await _client.dio.post(
        ApiEndpoints.reports,
        data: payload,
      );
      return ReportModel.fromJson(response.data);
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Report submission failed.';
      throw Exception(detail);
    }
  }

  Future<List<ReportModel>> getReports({
    int page = 1,
    int size = 20,
    String? scamType,
    String? status,
  }) async {
    try {
      final params = <String, dynamic>{
        'page': page,
        'size': size,
      };
      if (scamType != null && scamType != 'all') params['scam_type'] = scamType;
      if (status != null) params['status'] = status;

      final response = await _client.dio.get(
        ApiEndpoints.reports,
        queryParameters: params,
      );

      final items = response.data['items'] as List? ?? [];
      return items.map((i) => ReportModel.fromJson(Map<String, dynamic>.from(i))).toList();
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Could not fetch community threat feed.';
      throw Exception(detail);
    }
  }

  Future<ReportModel> getReportById(String id) async {
    try {
      final response = await _client.dio.get(ApiEndpoints.reportById(id));
      return ReportModel.fromJson(response.data);
    } on DioException catch (e) {
      throw Exception(e.response?.data?['detail'] ?? 'Report not found');
    }
  }

  Future<void> submitFeedback(String reportId, bool wasHelpful, {String? notes}) async {
    try {
      await _client.dio.post(
        ApiEndpoints.reportFeedback(reportId),
        data: {
          'was_helpful': wasHelpful,
          'feedback_notes': notes,
        },
      );
    } on DioException catch (e) {
      throw Exception(e.response?.data?['detail'] ?? 'Feedback submission failed');
    }
  }
}
