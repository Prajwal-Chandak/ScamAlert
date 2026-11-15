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

  Future<void> loadAll() async {
    _isLoading = true;
    notifyListeners();

    await Future.wait([
      fetchAlerts(),
      fetchNotifications(),
      fetchCampaigns(),
    ]);

    _isLoading = false;
    notifyListeners();
  }

  Future<void> fetchAlerts() async {
    try {
      _alerts = await _repo.getAlerts();
    } catch (_) {
      _alerts = [
        AlertModel(
          id: 'alt_01',
          title: 'Emergency Advisory: Fake Discom Power Cut SMS Wave',
          alertLevel: 'critical',
          category: 'electricity_bill',
          targetRegion: 'National',
          message: 'Citizens are advised never to install APK files received via SMS claiming power disconnection at 9:30 PM.',
          createdAt: DateTime.now().subtract(const Duration(hours: 3)).toIso8601String(),
        ),
        AlertModel(
          id: 'alt_02',
          title: 'High Alert: Digital Arrest Police Extortion Syndicate',
          alertLevel: 'critical',
          category: 'loan_blackmail',
          targetRegion: 'Maharashtra / Delhi-NCR',
          message: 'Scammers posing as Mumbai Police / CBI over Skype demanding RBI escrow verification deposits.',
          createdAt: DateTime.now().subtract(const Duration(hours: 6)).toIso8601String(),
        ),
      ];
    }
    notifyListeners();
  }

  Future<void> fetchNotifications() async {
    try {
      _notifications = await _repo.getNotifications();
    } catch (_) {
      _notifications = [
        NotificationModel(
          id: 'notif_01',
          title: 'New Syndicate Warning Dispatched',
          body: 'Operation BijliVani has updated threat indicators. Review precautions.',
          notificationType: 'alert',
          createdAt: DateTime.now().subtract(const Duration(minutes: 30)).toIso8601String(),
        ),
        NotificationModel(
          id: 'notif_02',
          title: 'Incident Report Verified',
          body: 'Your submitted report REP-9018 has been confirmed by CERT analysts.',
          notificationType: 'report_update',
          createdAt: DateTime.now().subtract(const Duration(hours: 2)).toIso8601String(),
        ),
      ];
    }
    notifyListeners();
  }

  Future<void> fetchCampaigns() async {
    try {
      _campaigns = await _repo.getCampaigns();
    } catch (_) {
      _campaigns = [
        CampaignModel(
          id: 'camp_bijlivani_2026',
          title: 'Operation BijliVani – Discom Power Cut SMS Wave',
          description: 'Phishing syndicate threatening electricity disconnection at 9:30 PM.',
          primaryCategory: 'electricity_bill',
          severity: 'critical',
          totalReportsCount: 342,
          totalFinancialLoss: 1845000.0,
          firstDetectedAt: '2026-11-10T00:00:00Z',
          lastActiveAt: DateTime.now().toIso8601String(),
        ),
        CampaignModel(
          id: 'camp_digital_arrest_cbix',
          title: 'Digital Arrest Cyber Extortion Syndicate',
          description: 'Perpetrators impersonating CBI and Mumbai Police officers over video calls.',
          primaryCategory: 'loan_blackmail',
          severity: 'critical',
          totalReportsCount: 189,
          totalFinancialLoss: 7420000.0,
          firstDetectedAt: '2026-11-08T00:00:00Z',
          lastActiveAt: DateTime.now().toIso8601String(),
        ),
      ];
    }
    notifyListeners();
  }

  Future<void> markAsRead(String id) async {
    final notif = _notifications.firstWhere((n) => n.id == id, orElse: () => _notifications.first);
    notif.isRead = true;
    notifyListeners();
    try {
      await _repo.markNotificationRead(id);
    } catch (_) {}
  }

  Future<void> markNotificationRead(String id) => markAsRead(id);
}
