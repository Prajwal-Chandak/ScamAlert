class AlertModel {
  final String id;
  final String? campaignId;
  final String title;
  final String alertLevel; // 'info', 'warning', 'critical'
  final String category;
  final String targetRegion;
  final String message;
  final bool isActive;
  final String createdAt;

  String get description => message;
  List<String> get recommendedActions => const [
    'Verify through official national helpline (1930)',
    'Do not click on unverified shortlinks or dial numbers in SMS',
  ];

  AlertModel({
    required this.id,
    this.campaignId,
    required this.title,
    required this.alertLevel,
    required this.category,
    required this.targetRegion,
    required this.message,
    this.isActive = true,
    required this.createdAt,
  });

  factory AlertModel.fromJson(Map<String, dynamic> json) {
    return AlertModel(
      id: json['id'] ?? '',
      campaignId: json['campaign_id'],
      title: json['title'] ?? '',
      alertLevel: json['alert_level'] ?? 'warning',
      category: json['category'] ?? 'general',
      targetRegion: json['target_region'] ?? 'National',
      message: json['message'] ?? '',
      isActive: json['is_active'] ?? true,
      createdAt: json['created_at'] ?? DateTime.now().toIso8601String(),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'campaign_id': campaignId,
    'title': title,
    'alert_level': alertLevel,
    'category': category,
    'target_region': targetRegion,
    'message': message,
    'is_active': isActive,
    'created_at': createdAt,
  };
}

class NotificationModel {
  final String id;
  final String? userId;
  final String? alertId;
  final String title;
  final String body;
  final String notificationType;
  bool isRead;
  final String createdAt;

  String get message => body;

  NotificationModel({
    required this.id,
    this.userId,
    this.alertId,
    required this.title,
    required this.body,
    required this.notificationType,
    this.isRead = false,
    required this.createdAt,
  });

  factory NotificationModel.fromJson(Map<String, dynamic> json) {
    return NotificationModel(
      id: json['id'] ?? '',
      userId: json['user_id'],
      alertId: json['alert_id'],
      title: json['title'] ?? '',
      body: json['body'] ?? '',
      notificationType: json['notification_type'] ?? 'alert',
      isRead: json['is_read'] ?? false,
      createdAt: json['created_at'] ?? DateTime.now().toIso8601String(),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'user_id': userId,
    'alert_id': alertId,
    'title': title,
    'body': body,
    'notification_type': notificationType,
    'is_read': isRead,
    'created_at': createdAt,
  };
}
