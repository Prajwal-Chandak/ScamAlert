# Android APK Build & Installation Guide

ScamAlert uses GitHub Actions (`.github/workflows/build-apk.yml`) to compile Android APKs cleanly in the cloud without requiring local Android Studio, Gradle, or Flutter SDK installations on developer laptops.

---

## 1. Pointing the APK to Your Live Backend URL
`mobile/lib/core/constants/api_endpoints.dart` reads the compile-time constant `API_BASE_URL`:
```dart
static const String defaultBaseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'http://10.0.2.2:8000/api/v1',
);
```
- **For Cloud/Live Demos:** In your GitHub repository go to **Settings -> Secrets and variables -> Actions -> New repository secret**, create **`API_BASE_URL`**, and set it to `https://<your-backend>/api/v1`.
- **On Any Installed APK (Dynamic Override):** Open the **Profile** tab inside the app and tap **Backend API Host Config** to switch live between `http://10.0.2.2:8000/api/v1` (Android Emulator), LAN IP (same Wi-Fi laptop), or HTTPS production without rebuilding!

---

## 2. Downloading Compiled APKs from GitHub Actions
1. Push your branch to GitHub (or open **Actions -> Build ScamAlert Android APK -> Run workflow**).
2. Wait for the `build-apk` job (`flutter analyze`, `flutter test`, `flutter build apk --release`, `flutter build apk --debug`) to show a green checkmark.
3. Scroll to the **Artifacts** section at the bottom of the workflow summary and download **`ScamAlert-Release-APK`** or **`ScamAlert-Debug-APK`**.
4. Unzip and install `app-release.apk` on your Android device (enable *Install unknown apps* if prompted).
