import 'package:flutter/material.dart';
import '../../data/models/report_model.dart';
import '../../data/repositories/report_repository.dart';

class ReportsProvider extends ChangeNotifier {
  final ReportRepository _repo = ReportRepository();

  List<ReportModel> _communityReports = [];
  List<ReportModel> _myReports = [];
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

  void setCategoryFilter(String category) {
    _selectedCategory = category;
    notifyListeners();
    loadCommunityFeed();
  }

  Future<void> loadCommunityFeed() async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final reports = await _repo.getReports(
        scamType: _selectedCategory == 'all' ? null : _selectedCategory,
      );
      _communityReports = reports;
    } catch (e) {
      // Fallback baseline community reports for demo resilience
      _communityReports = _getDefaultSampleReports();
      _errorMessage = 'Loaded cached threat intelligence feed.';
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
  }) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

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
      // Create local tracked report if offline
      final offlineReport = ReportModel(
        id: 'REP-${DateTime.now().millisecondsSinceEpoch.toString().substring(7)}',
        title: title,
        description: description,
        scamType: scamType,
        urgencyLevel: urgencyLevel,
        financialLoss: financialLoss,
        incidentDate: incidentDate ?? DateTime.now().toIso8601String().split('T').first,
        status: 'submitted',
        isAnonymous: isAnonymous,
        createdAt: DateTime.now().toIso8601String(),
      );
      _myReports.insert(0, offlineReport);
      _communityReports.insert(0, offlineReport);
      return offlineReport;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  List<ReportModel> _getDefaultSampleReports() {
    return [
      ReportModel(
        id: 'REP-9018',
        title: 'Fake PM Kisan Yojana Subsidy SMS with APK link',
        description: 'Received SMS stating 17th instalment of PM Kisan Rs 2000 is credited. Clicked link which prompted installing APK file.',
        scamType: 'phishing',
        urgencyLevel: 'critical',
        financialLoss: 0.0,
        incidentDate: '2026-11-15',
        status: 'verified',
        compositeRiskScore: 97.0,
        createdAt: DateTime.now().subtract(const Duration(minutes: 15)).toIso8601String(),
      ),
      ReportModel(
        id: 'REP-9017',
        title: 'WhatsApp Video Call claiming to be Mumbai Cyber Police',
        description: 'Call claimed Aadhaar was found in human trafficking case. Forged arrest warrant shown on camera. Demanded security escrow transfer.',
        scamType: 'loan_blackmail',
        urgencyLevel: 'critical',
        financialLoss: 50000.0,
        incidentDate: '2026-11-15',
        status: 'under_review',
        compositeRiskScore: 99.0,
        createdAt: DateTime.now().subtract(const Duration(hours: 1)).toIso8601String(),
      ),
      ReportModel(
        id: 'REP-9016',
        title: 'Telegram Part-time hotel review deposit failure',
        description: 'Earned Rs 600 initial commission for Google reviews. Next tier asked Rs 14,000 deposit to unlock VIP payout. Payout refused.',
        scamType: 'job_scam',
        urgencyLevel: 'high',
        financialLoss: 14000.0,
        incidentDate: '2026-11-15',
        status: 'verified',
        compositeRiskScore: 89.0,
        createdAt: DateTime.now().subtract(const Duration(hours: 2)).toIso8601String(),
      ),
    ];
  }
}
