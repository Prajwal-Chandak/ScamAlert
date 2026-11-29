import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../../data/models/user_model.dart';
import '../../data/repositories/auth_repository.dart';

class AuthProvider extends ChangeNotifier {
  final AuthRepository _repo = AuthRepository();

  UserModel? _currentUser;
  bool _isLoading = false;
  bool _isInitialized = false;
  bool _isDemoMode = false;
  String? _errorMessage;

  UserModel? get currentUser => _currentUser;
  bool get isAuthenticated => _currentUser != null && !_isDemoMode;
  bool get isDemoMode => _isDemoMode;
  bool get hasSession => _currentUser != null;
  bool get isInitialized => _isInitialized;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;

  String get userRole => _currentUser?.role ?? 'user';
  bool get isModerator => userRole == 'moderator' || userRole == 'admin';
  bool get isAdmin => userRole == 'admin';

  AuthProvider() {
    initAuth();
  }

  Future<void> initAuth() async {
    _isLoading = true;
    notifyListeners();

    try {
      final prefs = await SharedPreferences.getInstance();
      final token = prefs.getString('access_token');
      final savedUserJson = prefs.getString('user_profile');
      final savedDemo = prefs.getBool('is_demo_mode') ?? false;

      if (token != null && token.isNotEmpty) {
        _isDemoMode = false;
        try {
          _currentUser = await _repo.getCurrentUser();
          await prefs.setString('user_profile', jsonEncode(_currentUser!.toJson()));
        } catch (_) {
          if (savedUserJson != null) {
            _currentUser = UserModel.fromJson(jsonDecode(savedUserJson));
          } else {
            await _repo.clearAuth();
            _currentUser = null;
          }
        }
      } else if (savedDemo) {
        _isDemoMode = true;
        if (savedUserJson != null) {
          _currentUser = UserModel.fromJson(jsonDecode(savedUserJson));
        } else {
          await enterCompetitionDemoMode(role: 'user');
        }
      } else {
        _isDemoMode = false;
        _currentUser = null;
      }
    } catch (e) {
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      _currentUser = null;
    } finally {
      _isInitialized = true;
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> login(String email, String password) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final res = await _repo.login(email, password);
      _currentUser = res['user'];
      _isDemoMode = false;
      try {
        final prefs = await SharedPreferences.getInstance();
        await prefs.setBool('is_demo_mode', false);
        await prefs.setString('user_profile', jsonEncode(_currentUser!.toJson()));
      } catch (_) {}
      return true;
    } catch (e) {
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> register({
    required String fullName,
    required String email,
    required String password,
    String? phone,
  }) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final res = await _repo.register(fullName, email, password);
      _currentUser = res['user'];
      _isDemoMode = false;
      try {
        final prefs = await SharedPreferences.getInstance();
        await prefs.setBool('is_demo_mode', false);
        await prefs.setString('user_profile', jsonEncode(_currentUser!.toJson()));
      } catch (_) {}
      return true;
    } catch (e) {
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Explicit opt-in for Competition Demo Mode (strictly isolated from live backend auth).
  Future<void> enterCompetitionDemoMode({String role = 'user'}) async {
    _isLoading = true;
    _errorMessage = null;
    _isDemoMode = true;
    notifyListeners();

    try {
      await _repo.logout();
      if (role == 'admin') {
        _currentUser = UserModel(
          id: 'demo_admin_01',
          email: 'demo-admin@scamalert.local',
          fullName: 'Demo Command Admin',
          role: 'admin',
          reputationScore: 500,
        );
      } else if (role == 'moderator') {
        _currentUser = UserModel(
          id: 'demo_moderator_01',
          email: 'demo-analyst@scamalert.local',
          fullName: 'Demo Threat Analyst',
          role: 'moderator',
          reputationScore: 240,
        );
      } else {
        _currentUser = UserModel(
          id: 'demo_citizen_01',
          email: 'demo-citizen@scamalert.local',
          fullName: 'Competition Demo User',
          role: 'user',
          reputationScore: 82,
        );
      }

      try {
        final prefs = await SharedPreferences.getInstance();
        await prefs.setBool('is_demo_mode', true);
        await prefs.setString('user_profile', jsonEncode(_currentUser!.toJson()));
      } catch (_) {}
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> switchDemoRole(String role) => enterCompetitionDemoMode(role: role);
  Future<void> switchRole(String role) => enterCompetitionDemoMode(role: role);

  Future<void> exitCompetitionDemoMode() async {
    _isDemoMode = false;
    _currentUser = null;
    _errorMessage = null;
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setBool('is_demo_mode', false);
      await prefs.remove('user_profile');
    } catch (_) {}
    notifyListeners();
  }

  Future<void> logout() async {
    await _repo.logout();
    _isDemoMode = false;
    _currentUser = null;
    _errorMessage = null;
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setBool('is_demo_mode', false);
    } catch (_) {}
    notifyListeners();
  }

  Future<bool> deleteAccount() async {
    if (_isDemoMode) {
      await exitCompetitionDemoMode();
      return true;
    }
    _isLoading = true;
    notifyListeners();
    try {
      await _repo.deleteAccount();
      _currentUser = null;
      return true;
    } catch (e) {
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
}
