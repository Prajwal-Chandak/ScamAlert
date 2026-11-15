# ScamAlert Mobile Android Application (Stage 6)

**Framework:** Flutter 3.x / Dart 3.x  
**Application ID:** `com.scamalert.app`  
**App Name:** `ScamAlert`  
**Backend Target:** FastAPI Unified API (`/api/v1`) — `http://10.0.2.2:8000` (Android Emulator) or `http://127.0.0.1:8000` / LAN IP  

---

## 1. Design & Visual Identity

The mobile application is crafted to feel like a high-grade cybersecurity SaaS product, drawing inspiration from SOC telemetry consoles and modern digital defense platforms:
- **Obsidian Dark & Clean Light Themes:** Default dark palette featuring `#070B14` (Deep Obsidian background), `#0B1120` (Card surface), `#00E5A3` (Neon Emerald security accents), `#38BDF8` (Electric Cyan AI telemetry), and `#F43F5E` (Crimson threat alerts).
- **Security Score Hero Gauge:** Dynamic score card displaying active monitoring status ("82/100 SECURE") with telemetry counts (Threats Blocked, Early Alerts, Risky Access).
- **AI Neural Waveform Telemetry:** Equalizer waveform animation indicating real-time NLP, pgvector semantic similarity, and threat intelligence feeds.
- **Custom Cyber Bottom Navigation:** Includes an elevated glowing circular center **SCAN** button for instant threat scanning.
- **Explainable Threat Result Screen:** Expandable "Key Detections" accordion (Impersonation of bank, Unsolicited OTP, Suspicious phone number, Directive urgency) with severity tags and directive advice banners.

---

## 2. Directory Architecture

```
mobile/
├── android/
│   ├── app/
│   │   ├── src/main/
│   │   │   ├── AndroidManifest.xml       # com.scamalert.app, INTERNET, POST_NOTIFICATIONS
│   │   │   ├── kotlin/com/scamalert/app/MainActivity.kt
│   │   │   └── res/values/styles.xml
│   │   └── build.gradle                  # compileSdk 34, minSdk 21, applicationId com.scamalert.app
│   ├── build.gradle
│   └── settings.gradle
├── lib/
│   ├── main.dart                         # MultiProvider setup, theme bindings, routing
│   ├── core/
│   │   ├── constants/
│   │   │   ├── api_endpoints.dart        # Centralized REST paths (/api/v1)
│   │   │   └── app_colors.dart           # Cyber dark & light palette
│   │   ├── network/
│   │   │   └── api_client.dart           # Dio singleton with auth token refresh & configurable baseUrl
│   │   └── theme/
│   │       └── app_theme.dart            # Material 3 Dark & Light theme specifications
│   ├── data/
│   │   ├── models/
│   │   │   ├── alert_model.dart          # Alert & Notification models
│   │   │   ├── analysis_model.dart       # AnalysisResult, ExplainabilityFactor, IOC models
│   │   │   ├── campaign_model.dart       # Campaign intelligence models
│   │   │   ├── report_model.dart         # Incident report models
│   │   │   └── user_model.dart           # User profile & reputation models
│   │   └── repositories/
│   │       ├── alert_repository.dart     # Bulletins, in-app notifications, FCM device registration
│   │       ├── analysis_repository.dart  # Message, URL, Phone, and Screenshot OCR endpoints
│   │       ├── auth_repository.dart      # Login, registration, token refresh, DPDP account deletion
│   │       └── report_repository.dart    # Guided incident lodging, community feed, feedback
│   └── presentation/
│       ├── screens/
│       │   ├── main_navigation_shell.dart # 5-tab shell with elevated center SCAN button
│       │   ├── home/
│       │   │   └── home_screen.dart       # Dashboard, Risk Gauge, Telemetry wave, Quick audits
│       │   ├── checker/
│       │   │   ├── checker_screen.dart    # 4 modes (Message, URL, Phone, Screenshot), 1-tap presets
│       │   │   └── analysis_result_screen.dart # Verdict gauge, Key Detections accordion, IOCs, advice
│       │   ├── report/
│       │   │   └── report_incident_screen.dart # Guided reporting wizard with DPDP anonymous toggle
│       │   ├── community/
│       │   │   └── community_screen.dart  # Community threat feed, category chips, search, detail modal
│       │   ├── alerts/
│       │   │   └── alerts_screen.dart     # National early warnings, in-app notification center
│       │   ├── profile/
│       │   │   └── profile_screen.dart    # Citizen identity, my reports, evaluator role switcher, host config
│       │   └── auth/
│       │       ├── login_screen.dart      # Auth screen with 1-tap evaluator quick logins
│       │       └── register_screen.dart   # DPDP-compliant citizen registration
│       ├── state/
│       │   ├── alerts_provider.dart
│       │   ├── analysis_provider.dart
│       │   ├── auth_provider.dart
│       │   ├── reports_provider.dart
│       │   └── theme_provider.dart
│       └── widgets/
│           ├── custom_bottom_nav.dart     # Elevated center SCAN navigation
│           ├── detection_accordion.dart   # Key detections expandable list (Image 3)
│           ├── risk_gauge_card.dart       # Security score hero card (Image 1 & 2)
│           ├── scan_loading_dialog.dart   # Radar animation during neural scanning
│           ├── telemetry_wave_widget.dart # Animated equalizer waveform (Image 1)
│           └── threat_card.dart           # Masked IOC community report card
├── test/
│   └── widget_test.dart                  # Model contract and widget smoke tests
└── pubspec.yaml                          # Dependencies: dio, provider, shared_preferences, image_picker, intl
```

---

## 3. Running & Building the Application

### Prerequisites
1. Install the [Flutter SDK](https://docs.flutter.dev/get-started/install/windows) (version >= 3.0.0).
2. Ensure Android SDK (API 34) and Android Studio / Android Emulator are configured.
3. Start the FastAPI backend:
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Running on Android Emulator
```bash
cd mobile
flutter pub get
flutter run
```
*Note: The Android Emulator automatically routes `10.0.2.2:8000` to the host machine's port 8000.*

### Running on Physical Android Device (LAN)
1. Ensure phone and computer are on the same Wi-Fi network.
2. In the app, open **Profile** > **Backend API Host Config** and set:
   `http://<YOUR_COMPUTER_LOCAL_IP>:8000/api/v1`

### Building the Release APK
Execute the release build command from the `mobile` directory:
```bash
cd mobile
flutter build apk --release
```

**Output Artifact Location:**
```
mobile/build/app/outputs/flutter-apk/app-release.apk
```

---

## 4. Evaluator Quick-Testing Features
- **1-Tap Role Switcher:** In **Profile**, switch between `Citizen`, `Moderator`, and `Admin` in 1 tap without logging out.
- **Preset Threat Samples:** In **Scam Checker**, tap preset chips (*Electricity Disconnection*, *Bank KYC Suspended*, *Part-Time Job Telegram*, *Malicious URLs*, *Extortion Phone Numbers*) to test real-time analysis immediately.
- **Dark / Light Theme Toggle:** Accessible from the top right of the Profile screen.
- **Live / Offline Resilience:** Fully integrated with FastAPI backend endpoints (`/api/v1/analysis/*`, `/api/v1/reports`, `/api/v1/alerts`), with clean offline diagnostic baselines if the backend is unreachable.
