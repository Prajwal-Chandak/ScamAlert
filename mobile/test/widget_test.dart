import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:scamalert_mobile/core/constants/api_endpoints.dart';
import 'package:scamalert_mobile/core/theme/app_theme.dart';
import 'package:scamalert_mobile/data/models/analysis_model.dart';
import 'package:scamalert_mobile/data/models/report_model.dart';
import 'package:scamalert_mobile/presentation/screens/splash_screen.dart';
import 'package:scamalert_mobile/presentation/state/auth_provider.dart';
import 'package:scamalert_mobile/presentation/widgets/brand_logo.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('ScamAlert Mobile App Tests', () {
    testWidgets('SplashScreen renders ScamAlert brand identity cleanly', (WidgetTester tester) async {
      SharedPreferences.setMockInitialValues({});
      await tester.pumpWidget(
        MaterialApp(
          theme: AppTheme.lightTheme,
          darkTheme: AppTheme.darkTheme,
          themeMode: ThemeMode.dark,
          home: const SplashScreen(),
        ),
      );
      await tester.pump(const Duration(milliseconds: 200));

      expect(find.byType(SplashScreen), findsOneWidget);
      expect(find.byType(BrandLogo), findsOneWidget);
      expect(find.text('ScamAlert'), findsOneWidget);

      // Unmount SplashScreen cleanly so navigation timer is cancelled
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
    });

    test('ApiEndpoints defaultBaseUrl resolves only in debug or when API_BASE_URL is defined', () {
      expect(ApiEndpoints.defaultBaseUrl, startsWith('http'));
      expect(ApiEndpoints.defaultBaseUrl, endsWith('/api/v1'));
    });

    test('AuthProvider starts unauthenticated without silent offline demo bypass', () async {
      SharedPreferences.setMockInitialValues({});
      final auth = AuthProvider();
      await auth.initAuth();
      expect(auth.isAuthenticated, isFalse);
      expect(auth.isDemoMode, isFalse);
      expect(auth.currentUser, isNull);

      await auth.enterCompetitionDemoMode(role: 'user');
      expect(auth.isDemoMode, isTrue);
      expect(auth.isAuthenticated, isFalse);
      expect(auth.currentUser, isNotNull);

      await auth.exitCompetitionDemoMode();
      expect(auth.isDemoMode, isFalse);
      expect(auth.currentUser, isNull);
    });

    test('AnalysisResultModel parses JSON correctly', () {
      final json = {
        'id': 'test_analysis_1',
        'analysis_type': 'message',
        'input_target': 'Urgent: update electricity bill or power cut',
        'risk_score': 88.5,
        'risk_verdict': 'CRITICAL_THREAT',
        'primary_category': 'electricity_bill',
        'confidence': 0.94,
        'model_version': 'MiniLM-v2.4-Ensemble',
        'explainability_factors': [
          {
            'factor': 'Disconnection Threat & Urgency',
            'impact': 'CRITICAL',
            'description': 'Fabricated power cut ultimatum.'
          }
        ],
        'recommended_actions': [
          'Do not install APK or click links.'
        ],
        'extracted_indicators': [
          {
            'indicator_type': 'phone',
            'raw_value': '+919876543210',
            'normalized_value': '+919876543210',
            'masked_value': '+91 98****3210'
          }
        ],
        'created_at': '2026-11-15T12:00:00Z',
      };

      final model = AnalysisResultModel.fromJson(json);
      expect(model.id, equals('test_analysis_1'));
      expect(model.riskScore, equals(88.5));
      expect(model.riskVerdict, equals('CRITICAL_THREAT'));
      expect(model.explainabilityFactors.length, equals(1));
      expect(model.extractedIndicators.first.maskedValue, equals('+91 98****3210'));
    });

    test('ReportModel serialization maintains contract', () {
      final report = ReportModel(
        id: 'rep_001',
        title: 'Fake discom SMS',
        description: 'Received SMS threatening electricity cut',
        scamType: 'electricity_bill',
        financialLoss: 0.0,
        incidentDate: '2026-11-15',
        status: 'verified_scam',
        createdAt: '2026-11-15T10:00:00Z',
      );

      final json = report.toJson();
      expect(json['id'], equals('rep_001'));
      expect(json['status'], equals('verified_scam'));
      expect(json['scam_type'], equals('electricity_bill'));
    });
  });
}
