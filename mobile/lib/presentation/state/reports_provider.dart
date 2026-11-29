import 'package:flutter/material.dart';
import '../../data/models/report_model.dart';
import '../../data/repositories/report_repository.dart';

class ReportsProvider extends ChangeNotifier {
  final ReportRepository _repo = ReportRepository();

  List<ReportModel> _communityReports = [];
  final List<ReportModel> _myReports = [];
  bool _isLoading = false;
  String? _errorMessage;
  String _selectedCategory = 'all';

  List<ReportModel> get communityReports => _communityReports;
  List<ReportModel> get myReports => _myReports;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;
  String get selectedCategory => _selectedCategory;

  ReportsProvider() {
    loadCommunityFeed();
  }

  void setCategoryFilter(String category, {bool isDemoMode = false}) {
    _selectedCategory = category;
    notifyListeners();
    loadCommunityFeed(isDemoMode: isDemoMode);
  }

  Future<void> loadCommunityFeed({bool isDemoMode = false}) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    if (isDemoMode) {
      _communityReports = _getCompetitionDemoReports();
      _isLoading = false;
      notifyListeners();
      return;
    }

    try {
      final reports = await _repo.getReports(
        scamType: _selectedCategory == 'all' ? null : _selectedCategory,
      );
      _communityReports = reports;
    } catch (e) {
      _errorMessage = e.toString().replaceAll('Exception: ', '');
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<ReportModel?> submitIncidentReport({
    required String title,
    required String description,
    required String scamType,
    String urgencyLevel = 'medium',
    double financialLoss = 0.0,
    String? incidentDate,
    bool isAnonymous = false,
    List<Map<String, String>> extractedIndicators = const [],
    bool isDemoMode = false,
  }) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    if (isDemoMode) {
      await Future.delayed(const Duration(milliseconds: 300));
      final demoReport = ReportModel(
        id: 'DEMO-${DateTime.now().millisecondsSinceEpoch.toString().substring(7)}',
        title: '[DEMO] $title',
        description: description,
        scamType: scamType,
        urgencyLevel: urgencyLevel,
        financialLoss: financialLoss,
        incidentDate: incidentDate ?? DateTime.now().toIso8601String().split('T').first,
        status: 'demo_preview',
        isAnonymous: isAnonymous,
        createdAt: DateTime.now().toIso8601String(),
      );
      _myReports.insert(0, demoReport);
      _communityReports.insert(0, demoReport);
      _isLoading = false;
      notifyListeners();
      return demoReport;
    }

    try {
      final created = await _repo.submitReport(
        title: title,
        description: description,
        scamType: scamType,
        urgencyLevel: urgencyLevel,
        financialLoss: financialLoss,
        incidentDate: incidentDate,
        isAnonymous: isAnonymous,
        extractedIndicators: extractedIndicators,
      );
      _myReports.insert(0, created);
      _communityReports.insert(0, created);
      return created;
    } catch (e) {
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return null;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  List<ReportModel> _getCompetitionDemoReports() {
    return [
      ReportModel(
        id: 'DEMO-9018',
        title: '[DEMO] Fake PM Kisan Subsidy SMS with APK link',
        description: 'Sample demo scenario illustrating APK sideload phishing.',
        scamType: 'phishing',
        urgencyLevel: 'critical',
        financialLoss: 0.0,
        incidentDate: '2026-11-15',
        status: 'demo_preview',
        compositeRiskScore: 95.0,
        createdAt: DateTime.now().subtract(const Duration(minutes: 15)).toIso8601String(),
      ),
      ReportModel(
        id: 'DEMO-9017',
        title: '[DEMO] Fake Electricity Disconnection Threat SMS',
        description: 'Sample demo scenario illustrating utility disconnection coercion.',
        scamType: 'electricity_bill',
        urgencyLevel: 'critical',
        financialLoss: 2450.0,
        incidentDate: '2026-11-15',
        status: 'demo_preview',
        compositeRiskScore: 92.0,
        createdAt: DateTime.now().subtract(const Duration(hours: 1)).toIso8601String(),
      ),
    ];
  }
}
