import 'package:dio/dio.dart';
import '../../core/constants/api_endpoints.dart';
import '../../core/network/api_client.dart';
import '../models/analysis_model.dart';

class AnalysisRepository {
  final ApiClient _client = ApiClient();

  Future<AnalysisResultModel> analyzeMessage(String text) async {
    try {
      final response = await _client.dio.post(
        ApiEndpoints.analyzeMessage,
        data: {'message_text': text.trim()},
      );
      return AnalysisResultModel.fromJson(response.data);
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Message analysis request failed.';
      throw Exception(detail);
    }
  }

  Future<AnalysisResultModel> analyzeUrl(String url) async {
    try {
      final response = await _client.dio.post(
        ApiEndpoints.analyzeUrl,
        data: {'target_url': url.trim()},
      );
      return AnalysisResultModel.fromJson(response.data);
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'URL threat scan failed.';
      throw Exception(detail);
    }
  }

  Future<AnalysisResultModel> analyzePhone(String phone) async {
    try {
      final response = await _client.dio.post(
        ApiEndpoints.analyzePhone,
        data: {'phone_number': phone.trim()},
      );
      return AnalysisResultModel.fromJson(response.data);
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Phone intelligence lookup failed.';
      throw Exception(detail);
    }
  }

  Future<AnalysisResultModel> analyzeScreenshot(String filePath) async {
    try {
      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(
          filePath,
          filename: filePath.split('/').last,
        ),
      });

      final response = await _client.dio.post(
        ApiEndpoints.analyzeScreenshot,
        data: formData,
        options: Options(headers: {'Content-Type': 'multipart/form-data'}),
      );
      return AnalysisResultModel.fromJson(response.data);
    } on DioException catch (e) {
      final detail = e.response?.data?['detail'] ?? e.message ?? 'Screenshot OCR analysis failed.';
      throw Exception(detail);
    }
  }
}
