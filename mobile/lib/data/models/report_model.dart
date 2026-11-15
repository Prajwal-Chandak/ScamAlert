import 'analysis_model.dart';

class ReportModel {
  final String id;
  final String? reporterId;
  final String title;
  final String description;
  final String scamType;
  final String urgencyLevel;
  final double financialLoss;
  final String currency;
  final String incidentDate;
  final String status; // 'submitted', 'under_review', 'verified', 'rejected', 'resolved'
  final double compositeRiskScore;
  final double confidenceScore;
  final bool isAnonymous;
  final List<ExtractedIndicatorModel> extractedIndicators;
  final String createdAt;

  ReportModel({
    required this.id,
    this.reporterId,
    required this.title,
    required this.description,
    required this.scamType,
    this.urgencyLevel = 'medium',
    this.financialLoss = 0.0,
    this.currency = 'INR',
    required this.incidentDate,
    this.status = 'submitted',
    this.compositeRiskScore = 0.0,
    this.confidenceScore = 0.0,
    this.isAnonymous = false,
    this.extractedIndicators = const [],
    required this.createdAt,
  });

  factory ReportModel.fromJson(Map<String, dynamic> json) {
    return ReportModel(
      id: json['id'] ?? '',
      reporterId: json['reporter_id'],
      title: json['title'] ?? '',
      description: json['description'] ?? '',
      scamType: json['scam_type'] ?? 'other',
      urgencyLevel: json['urgency_level'] ?? 'medium',
      financialLoss: (json['financial_loss'] as num?)?.toDouble() ?? 0.0,
      currency: json['currency'] ?? 'INR',
      incidentDate: json['incident_date'] ?? DateTime.now().toIso8601String().split('T').first,
      status: json['status'] ?? 'submitted',
      compositeRiskScore: (json['composite_risk_score'] as num?)?.toDouble() ?? 0.0,
      confidenceScore: (json['confidence_score'] as num?)?.toDouble() ?? 0.0,
      isAnonymous: json['is_anonymous'] ?? false,
      extractedIndicators: (json['indicators'] as List? ?? json['extracted_indicators'] as List? ?? [])
          .map((i) => ExtractedIndicatorModel.fromJson(Map<String, dynamic>.from(i)))
          .toList(),
      createdAt: json['created_at'] ?? DateTime.now().toIso8601String(),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'reporter_id': reporterId,
    'title': title,
    'description': description,
    'scam_type': scamType,
    'urgency_level': urgencyLevel,
    'financial_loss': financialLoss,
    'currency': currency,
    'incident_date': incidentDate,
    'status': status,
    'composite_risk_score': compositeRiskScore,
    'confidence_score': confidenceScore,
    'is_anonymous': isAnonymous,
    'extracted_indicators': extractedIndicators.map((i) => i.toJson()).toList(),
    'created_at': createdAt,
  };
}
