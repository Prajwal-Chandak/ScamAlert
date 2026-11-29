import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../../data/models/analysis_model.dart';
import '../../data/repositories/analysis_repository.dart';

class AnalysisProvider extends ChangeNotifier {
  final AnalysisRepository _repo = AnalysisRepository();

  AnalysisResultModel? _currentResult;
  bool _isAnalyzing = false;
  String? _errorMessage;
  List<AnalysisResultModel> _history = [];

  AnalysisResultModel? get currentResult => _currentResult;
  bool get isAnalyzing => _isAnalyzing;
  String? get errorMessage => _errorMessage;
  List<AnalysisResultModel> get history => _history;

  AnalysisProvider() {
    _loadHistory();
  }

  Future<void> _loadHistory() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final list = prefs.getStringList('analysis_history') ?? [];
      _history = list.map((item) => AnalysisResultModel.fromJson(jsonDecode(item))).toList();
      notifyListeners();
    } catch (_) {}
  }

  Future<void> _saveToHistory(AnalysisResultModel result) async {
    try {
      _history.insert(0, result);
      if (_history.length > 20) _history = _history.sublist(0, 20);
      notifyListeners();

      final prefs = await SharedPreferences.getInstance();
      final list = _history.map((r) => jsonEncode(r.toJson())).toList();
      await prefs.setStringList('analysis_history', list);
    } catch (_) {}
  }

  Future<bool> analyzeMessage(String text, {bool isDemoMode = false}) async {
    _isAnalyzing = true;
    _errorMessage = null;
    notifyListeners();

    if (isDemoMode) {
      await Future.delayed(const Duration(milliseconds: 350));
      _currentResult = _createCompetitionDemoSample(
        type: 'message',
        target: text,
        category: 'electricity_bill',
        score: 91.5,
        verdict: 'CRITICAL_THREAT',
      );
      _isAnalyzing = false;
      notifyListeners();
      return true;
    }

    try {
      final res = await _repo.analyzeMessage(text);
      _currentResult = res;
      await _saveToHistory(res);
      return true;
    } catch (e) {
      _currentResult = null;
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return false;
    } finally {
      _isAnalyzing = false;
      notifyListeners();
    }
  }

  Future<bool> analyzeUrl(String url, {bool isDemoMode = false}) async {
    _isAnalyzing = true;
    _errorMessage = null;
    notifyListeners();

    if (isDemoMode) {
      await Future.delayed(const Duration(milliseconds: 350));
      _currentResult = _createCompetitionDemoSample(
        type: 'url',
        target: url,
        category: 'phishing',
        score: 84.0,
        verdict: 'SUSPICIOUS',
      );
      _isAnalyzing = false;
      notifyListeners();
      return true;
    }

    try {
      final res = await _repo.analyzeUrl(url);
      _currentResult = res;
      await _saveToHistory(res);
      return true;
    } catch (e) {
      _currentResult = null;
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return false;
    } finally {
      _isAnalyzing = false;
      notifyListeners();
    }
  }

  Future<bool> analyzePhone(String phone, {bool isDemoMode = false}) async {
    _isAnalyzing = true;
    _errorMessage = null;
    notifyListeners();

    if (isDemoMode) {
      await Future.delayed(const Duration(milliseconds: 350));
      _currentResult = _createCompetitionDemoSample(
        type: 'phone',
        target: phone,
        category: 'loan_blackmail',
        score: 76.0,
        verdict: 'SUSPICIOUS',
      );
      _isAnalyzing = false;
      notifyListeners();
      return true;
    }

    try {
      final res = await _repo.analyzePhone(phone);
      _currentResult = res;
      await _saveToHistory(res);
      return true;
    } catch (e) {
      _currentResult = null;
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return false;
    } finally {
      _isAnalyzing = false;
      notifyListeners();
    }
  }

  Future<bool> analyzeScreenshot(String filePath, {bool isDemoMode = false}) async {
    _isAnalyzing = true;
    _errorMessage = null;
    notifyListeners();

    if (isDemoMode) {
      await Future.delayed(const Duration(milliseconds: 350));
      _currentResult = _createCompetitionDemoSample(
        type: 'screenshot',
        target: 'Demo OCR Media Preview',
        category: 'upi_fraud',
        score: 86.0,
        verdict: 'CRITICAL_THREAT',
      );
      _isAnalyzing = false;
      notifyListeners();
      return true;
    }

    try {
      final res = await _repo.analyzeScreenshot(filePath);
      _currentResult = res;
      await _saveToHistory(res);
      return true;
    } catch (e) {
      _currentResult = null;
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return false;
    } finally {
      _isAnalyzing = false;
      notifyListeners();
    }
  }

  void clearResults() {
    _currentResult = null;
    _errorMessage = null;
    notifyListeners();
  }

  AnalysisResultModel _createCompetitionDemoSample({
    required String type,
    required String target,
    required String category,
    required double score,
    required String verdict,
  }) {
    return AnalysisResultModel(
      id: 'demo_sim_${DateTime.now().millisecondsSinceEpoch}',
      analysisType: type,
      inputTarget: target,
      riskScore: score,
      riskVerdict: verdict,
      primaryCategory: category,
      confidence: 0.88,
      modelVersion: 'COMPETITION DEMO SIMULATION (NOT LIVE API)',
      explainabilityFactors: [
        ExplainabilityFactorModel(
          factor: 'Competition Demo Preview Signal',
          impact: 'Simulated',
          description: 'Generated locally inside Competition Demo Mode. Switch to live backend sign-in for real ML & threat intel.',
        ),
      ],
      recommendedActions: [
        'Do not click unverified links or transfer money/OTP.',
        'For real financial fraud in India, call 1930 or report at cybercrime.gov.in.',
      ],
      extractedIndicators: [
        ExtractedIndicatorModel(
          indicatorType: type,
          rawValue: target.length > 30 ? target.substring(0, 30) : target,
          normalizedValue: target,
          maskedValue: target.length > 8 ? '${target.substring(0, 4)}***' : target,
        ),
      ],
      createdAt: DateTime.now().toIso8601String(),
    );
  }
}
