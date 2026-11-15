class ExplainabilityFactorModel {
  final String factor;
  final String impact;
  final String description;

  ExplainabilityFactorModel({
    required this.factor,
    required this.impact,
    required this.description,
  });

  factory ExplainabilityFactorModel.fromJson(Map<String, dynamic> json) {
    return ExplainabilityFactorModel(
      factor: json['factor'] ?? '',
      impact: json['impact'] ?? '',
      description: json['description'] ?? '',
    );
  }

  Map<String, dynamic> toJson() => {
    'factor': factor,
    'impact': impact,
    'description': description,
  };
}

class ExtractedIndicatorModel {
  final String indicatorType;
  final String rawValue;
  final String normalizedValue;
  final String maskedValue;

  ExtractedIndicatorModel({
    required this.indicatorType,
    required this.rawValue,
    required this.normalizedValue,
    required this.maskedValue,
  });

  factory ExtractedIndicatorModel.fromJson(Map<String, dynamic> json) {
    return ExtractedIndicatorModel(
      indicatorType: json['indicator_type'] ?? json['type'] ?? '',
      rawValue: json['raw_value'] ?? json['value'] ?? '',
      normalizedValue: json['normalized_value'] ?? '',
      maskedValue: json['masked_value'] ?? json['raw_value'] ?? '',
    );
  }

  Map<String, dynamic> toJson() => {
    'indicator_type': indicatorType,
    'raw_value': rawValue,
    'normalized_value': normalizedValue,
    'masked_value': maskedValue,
  };
}

class AnalysisResultModel {
  final String id;
  final String analysisType;
  final String? inputTarget;
  final double riskScore;
  final String riskVerdict;
  final String primaryCategory;
  final double confidence;
  final String modelVersion;
  final List<ExplainabilityFactorModel> explainabilityFactors;
  final List<String> recommendedActions;
  final List<ExtractedIndicatorModel> extractedIndicators;
  final String createdAt;

  AnalysisResultModel({
    required this.id,
    required this.analysisType,
    this.inputTarget,
    required this.riskScore,
    required this.riskVerdict,
    required this.primaryCategory,
    required this.confidence,
    required this.modelVersion,
    required this.explainabilityFactors,
    required this.recommendedActions,
    required this.extractedIndicators,
    required this.createdAt,
  });

  factory AnalysisResultModel.fromJson(Map<String, dynamic> json) {
    return AnalysisResultModel(
      id: json['id'] ?? '',
      analysisType: json['analysis_type'] ?? 'message',
      inputTarget: json['input_target'],
      riskScore: (json['risk_score'] as num?)?.toDouble() ?? 0.0,
      riskVerdict: json['risk_verdict'] ?? 'UNKNOWN',
      primaryCategory: json['primary_category'] ?? 'other',
      confidence: (json['confidence'] as num?)?.toDouble() ?? 0.0,
      modelVersion: json['model_version'] ?? 'MiniLM-v2.4-Ensemble',
      explainabilityFactors: (json['explainability_factors'] as List? ?? [])
          .map((f) => ExplainabilityFactorModel.fromJson(Map<String, dynamic>.from(f)))
          .toList(),
      recommendedActions: (json['recommended_actions'] as List? ?? [])
          .map((a) => a.toString())
          .toList(),
      extractedIndicators: (json['extracted_indicators'] as List? ?? [])
          .map((i) => ExtractedIndicatorModel.fromJson(Map<String, dynamic>.from(i)))
          .toList(),
      createdAt: json['created_at'] ?? DateTime.now().toIso8601String(),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'analysis_type': analysisType,
    'input_target': inputTarget,
    'risk_score': riskScore,
    'risk_verdict': riskVerdict,
    'primary_category': primaryCategory,
    'confidence': confidence,
    'model_version': modelVersion,
    'explainability_factors': explainabilityFactors.map((f) => f.toJson()).toList(),
    'recommended_actions': recommendedActions,
    'extracted_indicators': extractedIndicators.map((i) => i.toJson()).toList(),
    'created_at': createdAt,
  };
}
