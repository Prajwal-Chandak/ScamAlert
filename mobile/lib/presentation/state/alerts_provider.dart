import 'package:flutter/material.dart';
import '../../data/models/alert_model.dart';
import '../../data/models/campaign_model.dart';
import '../../data/repositories/alert_repository.dart';

class AlertsProvider extends ChangeNotifier {
  final AlertRepository _repo = AlertRepository();

  List<AlertModel> _alerts = [];
  List<NotificationModel> _notifications = [];
  List<CampaignModel> _campaigns = [];
  bool _isLoading = false;
  String? _errorMessage;

  List<AlertModel> get alerts => _alerts;
  List<NotificationModel> get notifications => _notifications;
  List<CampaignModel> get campaigns => _campaigns;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;

  int get unreadCount => _notifications.where((n) => !n.isRead).length;

  AlertsProvider() {
    loadAll();
  }

  Future<void> loadAll({bool isDemoMode = false}) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    await Future.wait([
      fetchAlerts(isDemoMode: isDemoMode),
      fetchNotifications(isDemoMode: isDemoMode),
      fetchCampaigns(isDemoMode: isDemoMode),
    ]);

    _isLoading = false;
    notifyListeners();
  }

  Future<void> fetchAlerts({bool isDemoMode = false}) async {
    if (isDemoMode) {
      _alerts = [
        AlertModel(
          id: 'demo_alt_01',
          title: '[DEMO] Sample Advisory: Discom Power Cut SMS Wave',
          alertLevel: 'critical',
          category: 'electricity_bill',
          targetRegion: 'National',
          message: 'Competition Demo preview alert. Connect to the live backend to view real verified advisories.',
          createdAt: DateTime.now().subtract(const Duration(hours: 3)).toIso8601String(),
        ),
      ];
      notifyListeners();
      return;
    }

    try {
      _alerts = await _repo.getAlerts();
    } catch (e) {
      _errorMessage = e.toString().replaceAll('Exception: ', '');
    }
    notifyListeners();
  }

  Future<void> fetchNotifications({bool isDemoMode = false}) async {
    if (isDemoMode) {
      _notifications = [
        NotificationModel(
          id: 'demo_notif_01',
          title: '[DEMO] Sample Notification',
          body: 'Simulated notification shown only in Competition Demo Mode.',
          notificationType: 'alert',
          createdAt: DateTime.now().subtract(const Duration(minutes: 30)).toIso8601String(),
        ),
      ];
      notifyListeners();
      return;
    }

    try {
      _notifications = await _repo.getNotifications();
    } catch (_) {
      // Unauthenticated users or offline backend will keep live notifications empty
    }
    notifyListeners();
  }

  Future<void> fetchCampaigns({bool isDemoMode = false}) async {
    if (isDemoMode) {
      _campaigns = [
        CampaignModel(
          id: 'demo_camp_01',
          title: '[DEMO] Sample Phishing Cluster',
          description: 'Competition Demo sample cluster for presentation walkthroughs.',
          primaryCategory: 'electricity_bill',
          severity: 'critical',
          totalReportsCount: 12,
          totalFinancialLoss: 45000.0,
          firstDetectedAt: '2026-11-10T00:00:00Z',
          lastActiveAt: DateTime.now().toIso8601String(),
        ),
      ];
      notifyListeners();
      return;
    }

    try {
      _campaigns = await _repo.getCampaigns();
    } catch (e) {
      _errorMessage ??= e.toString().replaceAll('Exception: ', '');
    }
    notifyListeners();
  }

  Future<void> markAsRead(String id) async {
    final idx = _notifications.indexWhere((n) => n.id == id);
    if (idx != -1) {
      _notifications[idx].isRead = true;
      notifyListeners();
    }
    try {
      await _repo.markNotificationRead(id);
    } catch (_) {}
  }

  Future<void> markNotificationRead(String id) => markAsRead(id);
}
