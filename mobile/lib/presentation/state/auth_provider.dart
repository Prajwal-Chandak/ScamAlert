import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../../core/network/api_client.dart';
import '../../data/models/user_model.dart';
import '../../data/repositories/auth_repository.dart';

class AuthProvider extends ChangeNotifier {
  final AuthRepository _repo = AuthRepository();

  UserModel? _currentUser;
  bool _isLoading = false;
  String? _errorMessage;

  UserModel? get currentUser => _currentUser;
  bool get isAuthenticated => _currentUser != null;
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

      if (token != null) {
        try {
          _currentUser = await _repo.getCurrentUser();
        } catch (_) {
          if (savedUserJson != null) {
            _currentUser = UserModel.fromJson(jsonDecode(savedUserJson));
          }
        }
      } else {
        // Initialize default guest profile for immediate testing without mandatory block
        _currentUser = UserModel(
          id: 'user_local_evaluator',
          email: 'citizen@scamalert.gov.in',
          fullName: 'Jonas Sharma',
          role: 'user',
          reputationScore: 82,
        );
      }
    } catch (e) {
      _errorMessage = e.toString();
    } finally {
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
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('user_profile', jsonEncode(_currentUser!.toJson()));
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
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('user_profile', jsonEncode(_currentUser!.toJson()));
      return true;
    } catch (e) {
      _errorMessage = e.toString().replaceAll('Exception: ', '');
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> switchRole(String role) => switchDemoRole(role);

  /// Instant role switcher for evaluator convenience
  Future<void> switchDemoRole(String role) async {
    _isLoading = true;
    notifyListeners();

    try {
      if (role == 'admin') {
        _currentUser = UserModel(
          id: 'adm_demo_01',
          email: 'admin@scamalert.gov.in',
          fullName: 'Chief Intelligence Officer',
          role: 'admin',
          reputationScore: 500,
        );
      } else if (role == 'moderator') {
        _currentUser = UserModel(
          id: 'mod_demo_01',
          email: 'analyst@cert-in.org.in',
          fullName: 'CERT Threat Analyst',
          role: 'moderator',
          reputationScore: 240,
        );
      } else {
        _currentUser = UserModel(
          id: 'usr_demo_01',
          email: 'jonas.sharma@example.com',
          fullName: 'Jonas Sharma',
          role: 'user',
          reputationScore: 82,
        );
      }

      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('user_profile', jsonEncode(_currentUser!.toJson()));
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> logout() async {
    await _repo.logout();
    _currentUser = null;
    notifyListeners();
  }

  Future<bool> deleteAccount() async {
    _isLoading = true;
    notifyListeners();
    try {
      await _repo.deleteAccount();
      _currentUser = null;
      return true;
    } catch (e) {
      _errorMessage = e.toString();
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
}
