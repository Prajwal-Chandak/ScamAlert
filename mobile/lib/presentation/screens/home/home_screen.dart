import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../../core/constants/app_colors.dart';
import '../../state/auth_provider.dart';
import '../../state/alerts_provider.dart';
import '../../state/reports_provider.dart';
import '../../widgets/brand_logo.dart';
import '../../widgets/risk_gauge_card.dart';
import '../../widgets/telemetry_wave_widget.dart';
import '../../widgets/threat_card.dart';
import '../checker/checker_screen.dart';
import '../report/report_incident_screen.dart';

class HomeScreen extends StatelessWidget {
  final Function(int)? onNavigateTab;

  const HomeScreen({super.key, this.onNavigateTab});

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final authProvider = context.watch<AuthProvider>();
    final alertsProvider = context.watch<AlertsProvider>();
    final reportsProvider = context.watch<ReportsProvider>();

    final user = authProvider.currentUser;
    final userName = user?.fullName.toUpperCase() ?? 'CITIZEN';

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.lightBackground,
      appBar: AppBar(
        backgroundColor: Colors.transparent,
        elevation: 0,
        titleSpacing: 20,
        title: Row(
          children: [
            const BrandLogo(size: 38, showWordmark: false),
            const SizedBox(width: 12),
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'WELCOME $userName',
                  style: TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.w900,
                    letterSpacing: 1.2,
                    color: isDark ? AppColors.darkTextPrimary : AppColors.lightTextPrimary,
                  ),
                ),
                Row(
                  children: [
                    Container(
                      width: 6,
                      height: 6,
                      decoration: const BoxDecoration(
                        shape: BoxShape.circle,
                        color: AppColors.cyberGreen,
                      ),
                    ),
                    const SizedBox(width: 5),
                    Text(
                      'AI Sentinel: Active Monitoring',
                      style: TextStyle(
                        fontSize: 10,
                        fontWeight: FontWeight.w600,
                        color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ],
        ),
        actions: [
          IconButton(
            icon: Stack(
              clipBehavior: Clip.none,
              children: [
                const Icon(Icons.notifications_none_rounded),
                if (alertsProvider.unreadCount > 0)
                  Positioned(
                    right: -2,
                    top: -2,
                    child: Container(
                      padding: const EdgeInsets.all(4),
                      decoration: const BoxDecoration(
                        color: AppColors.crimsonAlert,
                        shape: BoxShape.circle,
                      ),
                      child: Text(
                        '${alertsProvider.unreadCount}',
                        style: const TextStyle(
                          fontSize: 9,
                          fontWeight: FontWeight.bold,
                          color: Colors.white,
                        ),
                      ),
                    ),
                  ),
              ],
            ),
            onPressed: () {
              if (onNavigateTab != null) {
                onNavigateTab!(3); // Alerts tab
              }
            },
          ),
          const SizedBox(width: 12),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: () async {
          final isDemo = authProvider.isDemoMode;
          await Future.wait([
            alertsProvider.loadAll(isDemoMode: isDemo),
            reportsProvider.loadCommunityFeed(isDemoMode: isDemo),
          ]);
        },
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
          physics: const AlwaysScrollableScrollPhysics(parent: BouncingScrollPhysics()),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              if (authProvider.isDemoMode)
                Container(
                  margin: const EdgeInsets.only(bottom: 14),
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                  decoration: BoxDecoration(
                    color: AppColors.warningAmber.withOpacity(0.14),
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: AppColors.warningAmber.withOpacity(0.5)),
                  ),
                  child: const Row(
                    children: [
                      Icon(Icons.science_outlined, size: 18, color: AppColors.warningAmber),
                      SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          'COMPETITION DEMO MODE ACTIVE — Simulated local preview data only.',
                          style: TextStyle(fontSize: 11, fontWeight: FontWeight.w800, color: AppColors.warningAmber),
                        ),
                      ),
                    ],
                  ),
                ),

              if (!authProvider.isDemoMode && (alertsProvider.errorMessage != null || reportsProvider.errorMessage != null))
                Container(
                  margin: const EdgeInsets.only(bottom: 14),
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: AppColors.dangerRose.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: AppColors.dangerRose.withOpacity(0.45)),
                  ),
                  child: Row(
                    children: [
                      const Icon(Icons.cloud_off_rounded, size: 18, color: AppColors.dangerRose),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          alertsProvider.errorMessage ?? reportsProvider.errorMessage ?? 'Unable to reach live backend.',
                          style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w600, color: AppColors.dangerRose),
                        ),
                      ),
                    ],
                  ),
                ),

              // Live Intelligence Summary Card
              RiskGaugeCard(
                score: authProvider.isDemoMode ? 82 : (alertsProvider.alerts.isEmpty ? 90 : 72),
                statusLabel: authProvider.isDemoMode
                    ? 'DEMO PREVIEW'
                    : (alertsProvider.errorMessage != null ? 'SYNC ERROR' : 'LIVE CONNECTED'),
                threatsBlocked: reportsProvider.communityReports.length,
                earlyAlerts: alertsProvider.alerts.length,
                riskyAccess: alertsProvider.campaigns.length,
                onScanTap: () {
                  if (onNavigateTab != null) {
                    onNavigateTab!(1); // Checker tab
                  }
                },
              ),

              const SizedBox(height: 20),

              // AI Analysis Equalizer Waveform Telemetry (Matches Image 1)
              const TelemetryWaveWidget(
                title: 'AI Threat Telemetry',
                subtitle: 'Continuous NLP, pgvector semantic similarity & threat intelligence feeds active.',
                isLive: true,
              ),

              const SizedBox(height: 22),

              // Quick Actions Grid (Matches Image 2)
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    'QUICK SCAM AUDIT',
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.1,
                      color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                    ),
                  ),
                  Text(
                    'Zero-Knowledge Client',
                    style: TextStyle(
                      fontSize: 10,
                      fontWeight: FontWeight.w600,
                      color: isDark ? AppColors.darkTextSecondary.withOpacity(0.6) : AppColors.lightTextSecondary,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: _buildActionTile(
                      context,
                      isDark: isDark,
                      icon: Icons.chat_bubble_outline_rounded,
                      iconColor: AppColors.cyberGreen,
                      title: 'Check SMS',
                      subtitle: 'NLP Detector',
                      onTap: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const CheckerScreen(initialTabIndex: 0),
                          ),
                        );
                      },
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: _buildActionTile(
                      context,
                      isDark: isDark,
                      icon: Icons.link_rounded,
                      iconColor: AppColors.electricBlue,
                      title: 'Verify Link',
                      subtitle: 'Safe Browsing',
                      onTap: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const CheckerScreen(initialTabIndex: 1),
                          ),
                        );
                      },
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: _buildActionTile(
                      context,
                      isDark: isDark,
                      icon: Icons.phone_outlined,
                      iconColor: AppColors.amberAlert,
                      title: 'Caller Check',
                      subtitle: 'Blacklist Sync',
                      onTap: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const CheckerScreen(initialTabIndex: 2),
                          ),
                        );
                      },
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: _buildActionTile(
                      context,
                      isDark: isDark,
                      icon: Icons.camera_alt_outlined,
                      iconColor: const Color(0xFFA855F7),
                      title: 'OCR Media',
                      subtitle: 'Screenshot Scan',
                      onTap: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const CheckerScreen(initialTabIndex: 3),
                          ),
                        );
                      },
                    ),
                  ),
                ],
              ),

              const SizedBox(height: 24),

              // Emergency Report Incident Banner
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(18),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                    colors: [
                      Color(0xFF881337),
                      Color(0xFF4C0519),
                    ],
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                  ),
                  borderRadius: BorderRadius.circular(20),
                  boxShadow: [
                    BoxShadow(
                      color: AppColors.crimsonAlert.withOpacity(0.25),
                      blurRadius: 16,
                      offset: const Offset(0, 4),
                    ),
                  ],
                ),
                child: Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: Colors.white.withOpacity(0.12),
                        shape: BoxShape.circle,
                      ),
                      child: const Icon(
                        Icons.campaign_rounded,
                        color: Colors.white,
                        size: 28,
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text(
                            'Encountered a Scam?',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 15,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                          const SizedBox(height: 3),
                          Text(
                            'Report it immediately to warn fellow citizens and disrupt active fraud campaigns.',
                            style: TextStyle(
                              color: Colors.white.withOpacity(0.85),
                              fontSize: 11,
                              height: 1.35,
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(width: 8),
                    ElevatedButton(
                      onPressed: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const ReportIncidentScreen(),
                          ),
                        );
                      },
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.white,
                        foregroundColor: AppColors.crimsonAlert,
                        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                      ),
                      child: const Text(
                        'Report',
                        style: TextStyle(fontWeight: FontWeight.w800, fontSize: 12),
                      ),
                    ),
                  ],
                ),
              ),

              const SizedBox(height: 28),

              // National Early Warning Bulletins Preview
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    'NATIONAL EARLY WARNINGS',
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.1,
                      color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                    ),
                  ),
                  if (onNavigateTab != null)
                    TextButton(
                      onPressed: () => onNavigateTab!(3),
                      child: const Text(
                        'View All',
                        style: TextStyle(fontSize: 12, color: AppColors.electricBlue),
                      ),
                    ),
                ],
              ),
              const SizedBox(height: 8),
              if (alertsProvider.alerts.isNotEmpty)
                ...alertsProvider.alerts.take(2).map((alert) {
                  return Container(
                    margin: const EdgeInsets.only(bottom: 10),
                    padding: const EdgeInsets.all(14),
                    decoration: BoxDecoration(
                      color: isDark ? AppColors.darkCard : Colors.white,
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(
                        color: alert.alertLevel == 'critical'
                            ? AppColors.crimsonAlert.withOpacity(0.4)
                            : (isDark ? AppColors.darkBorder : AppColors.lightBorder),
                      ),
                    ),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Icon(
                          Icons.warning_amber_rounded,
                          color: alert.alertLevel == 'critical'
                              ? AppColors.crimsonAlert
                              : AppColors.amberAlert,
                          size: 22,
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                alert.title,
                                style: const TextStyle(
                                  fontSize: 13,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                              const SizedBox(height: 4),
                              Text(
                                alert.description,
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                                style: TextStyle(
                                  fontSize: 11,
                                  color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  );
                })
              else
                Container(
                  padding: const EdgeInsets.all(16),
                  alignment: Alignment.center,
                  child: const Text('No active national alerts at this time.'),
                ),

              const SizedBox(height: 20),

              // Recent Community Threat Intelligence
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    'RECENT THREAT FEED',
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.1,
                      color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                    ),
                  ),
                  if (onNavigateTab != null)
                    TextButton(
                      onPressed: () => onNavigateTab!(2),
                      child: const Text(
                        'Feed',
                        style: TextStyle(fontSize: 12, color: AppColors.cyberGreen),
                      ),
                    ),
                ],
              ),
              const SizedBox(height: 8),
              if (reportsProvider.communityReports.isNotEmpty)
                ...reportsProvider.communityReports.take(2).map((rep) {
                  return ThreatCard(report: rep);
                })
              else
                Container(
                  padding: const EdgeInsets.all(16),
                  alignment: Alignment.center,
                  child: const Text('Threat intelligence feed is updating...'),
                ),

              const SizedBox(height: 24),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildActionTile(
    BuildContext context, {
    required bool isDark,
    required IconData icon,
    required Color iconColor,
    required String title,
    required String subtitle,
    required VoidCallback onTap,
  }) {
    return Container(
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
        ),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(isDark ? 0.2 : 0.04),
            blurRadius: 10,
            offset: const Offset(0, 3),
          ),
        ],
      ),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(16),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
            child: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: iconColor.withOpacity(0.12),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(icon, color: iconColor, size: 20),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        title,
                        style: TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                          color: isDark ? AppColors.darkTextPrimary : AppColors.lightTextPrimary,
                        ),
                      ),
                      Text(
                        subtitle,
                        style: TextStyle(
                          fontSize: 10,
                          color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
