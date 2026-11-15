class CampaignIndicatorSummary {
  final String type;
  final String value;
  final int threat;

  CampaignIndicatorSummary({
    required this.type,
    required this.value,
    this.threat = 90,
  });

  factory CampaignIndicatorSummary.fromJson(Map<String, dynamic> json) {
    return CampaignIndicatorSummary(
      type: json['type'] ?? 'ioc',
      value: json['value'] ?? '',
      threat: json['threat'] ?? 90,
    );
  }

  Map<String, dynamic> toJson() => {
    'type': type,
    'value': value,
    'threat': threat,
  };
}

class CampaignModel {
  final String id;
  final String title;
  final String description;
  final String primaryCategory;
  final String severity; // 'low', 'medium', 'high', 'critical'
  final int totalReportsCount;
  final double totalFinancialLoss;
  final String status; // 'active', 'contained', 'dormant'
  final List<CampaignIndicatorSummary> indicatorsSummary;
  final String firstDetectedAt;
  final String lastActiveAt;

  String get name => title;
  int get reportCount => totalReportsCount;
  double get totalLoss => totalFinancialLoss;

  CampaignModel({
    required this.id,
    required this.title,
    required this.description,
    required this.primaryCategory,
    this.severity = 'high',
    this.totalReportsCount = 0,
    this.totalFinancialLoss = 0.0,
    this.status = 'active',
    this.indicatorsSummary = const [],
    required this.firstDetectedAt,
    required this.lastActiveAt,
  });

  factory CampaignModel.fromJson(Map<String, dynamic> json) {
    return CampaignModel(
      id: json['id'] ?? '',
      title: json['title'] ?? '',
      description: json['description'] ?? '',
      primaryCategory: json['primary_category'] ?? 'other',
      severity: json['severity'] ?? 'high',
      totalReportsCount: json['total_reports_count'] ?? 0,
      totalFinancialLoss: (json['total_financial_loss'] as num?)?.toDouble() ?? 0.0,
      status: json['status'] ?? 'active',
      indicatorsSummary: (json['indicators_summary'] as List? ?? [])
          .map((i) => CampaignIndicatorSummary.fromJson(Map<String, dynamic>.from(i)))
          .toList(),
      firstDetectedAt: json['first_detected_at'] ?? DateTime.now().toIso8601String(),
      lastActiveAt: json['last_active_at'] ?? DateTime.now().toIso8601String(),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'title': title,
    'description': description,
    'primary_category': primaryCategory,
    'severity': severity,
    'total_reports_count': totalReportsCount,
    'total_financial_loss': totalFinancialLoss,
    'status': status,
    'indicators_summary': indicatorsSummary.map((i) => i.toJson()).toList(),
    'first_detected_at': firstDetectedAt,
    'last_active_at': lastActiveAt,
  };
}
