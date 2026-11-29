import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:image_picker/image_picker.dart';
import 'package:provider/provider.dart';
import '../../../core/constants/app_colors.dart';
import '../../state/analysis_provider.dart';
import '../../state/auth_provider.dart';
import '../../widgets/scan_loading_dialog.dart';
import 'analysis_result_screen.dart';

class CheckerScreen extends StatefulWidget {
  final int initialTabIndex;

  const CheckerScreen({super.key, this.initialTabIndex = 0});

  @override
  State<CheckerScreen> createState() => _CheckerScreenState();
}

class _CheckerScreenState extends State<CheckerScreen> with SingleTickerProviderStateMixin {
  late TabController _tabController;
  final TextEditingController _messageController = TextEditingController();
  final TextEditingController _urlController = TextEditingController();
  final TextEditingController _phoneController = TextEditingController();
  String? _selectedImagePath;

  final ImagePicker _picker = ImagePicker();

  @override
  void initState() {
    super.initState();
    _tabController = TabController(
      length: 4,
      vsync: this,
      initialIndex: widget.initialTabIndex.clamp(0, 3),
    );
  }

  @override
  void dispose() {
    _tabController.dispose();
    _messageController.dispose();
    _urlController.dispose();
    _phoneController.dispose();
    super.dispose();
  }

  void _loadPresetMessage(String text) {
    setState(() {
      _messageController.text = text;
    });
  }

  void _loadPresetUrl(String url) {
    setState(() {
      _urlController.text = url;
    });
  }

  void _loadPresetPhone(String phone) {
    setState(() {
      _phoneController.text = phone;
    });
  }

  Future<void> _pasteClipboard(TextEditingController controller) async {
    final data = await Clipboard.getData(Clipboard.kTextPlain);
    if (data?.text != null) {
      setState(() {
        controller.text = data!.text!;
      });
    }
  }

  Future<void> _pickImage(ImageSource source) async {
    try {
      final XFile? image = await _picker.pickImage(
        source: source,
        maxWidth: 1920,
        maxHeight: 1920,
        imageQuality: 85,
      );
      if (image != null) {
        setState(() {
          _selectedImagePath = image.path;
        });
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Could not access image: $e')),
      );
    }
  }

  Future<void> _runAnalysis(String type) async {
    final provider = context.read<AnalysisProvider>();
    final isDemo = context.read<AuthProvider>().isDemoMode;
    FocusScope.of(context).unfocus();

    ScanLoadingDialog.show(context, scanningType: type);

    bool success = false;
    if (type == 'message') {
      if (_messageController.text.trim().isEmpty) {
        ScanLoadingDialog.hide(context);
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please enter or paste a message to analyze.')),
        );
        return;
      }
      success = await provider.analyzeMessage(_messageController.text.trim(), isDemoMode: isDemo);
    } else if (type == 'url') {
      if (_urlController.text.trim().isEmpty) {
        ScanLoadingDialog.hide(context);
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please enter a website link to check.')),
        );
        return;
      }
      success = await provider.analyzeUrl(_urlController.text.trim(), isDemoMode: isDemo);
    } else if (type == 'phone') {
      if (_phoneController.text.trim().isEmpty) {
        ScanLoadingDialog.hide(context);
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please enter a phone number.')),
        );
        return;
      }
      success = await provider.analyzePhone(_phoneController.text.trim(), isDemoMode: isDemo);
    } else if (type == 'screenshot') {
      if (_selectedImagePath == null) {
        ScanLoadingDialog.hide(context);
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please select or capture a screenshot first.')),
        );
        return;
      }
      success = await provider.analyzeScreenshot(_selectedImagePath!, isDemoMode: isDemo);
    }

    ScanLoadingDialog.hide(context);

    if (success && provider.currentResult != null && mounted) {
      Navigator.of(context).push(
        MaterialPageRoute(
          builder: (_) => AnalysisResultScreen(result: provider.currentResult!),
        ),
      );
    } else if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            provider.errorMessage ?? 'Threat scan failed. Verify backend connection and authentication.',
          ),
          backgroundColor: AppColors.dangerRose,
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.lightBackground,
      appBar: AppBar(
        title: const Text('Scam Threat Checker'),
        centerTitle: true,
        backgroundColor: Colors.transparent,
        elevation: 0,
        bottom: TabBar(
          controller: _tabController,
          indicatorColor: AppColors.cyberGreen,
          indicatorWeight: 3,
          labelColor: AppColors.cyberGreen,
          unselectedLabelColor: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
          labelStyle: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13),
          tabs: const [
            Tab(icon: Icon(Icons.chat_bubble_outline), text: 'Message'),
            Tab(icon: Icon(Icons.link_rounded), text: 'URL'),
            Tab(icon: Icon(Icons.phone_outlined), text: 'Phone'),
            Tab(icon: Icon(Icons.camera_alt_outlined), text: 'Screenshot'),
          ],
        ),
      ),
      body: TabBarView(
        controller: _tabController,
        children: [
          _buildMessageTab(isDark),
          _buildUrlTab(isDark),
          _buildPhoneTab(isDark),
          _buildScreenshotTab(isDark),
        ],
      ),
    );
  }

  Widget _buildMessageTab(bool isDark) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'SUSPICIOUS MESSAGE TEXT',
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.1,
                  color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                ),
              ),
              TextButton.icon(
                onPressed: () => _pasteClipboard(_messageController),
                icon: const Icon(Icons.content_paste_rounded, size: 16),
                label: const Text('Paste'),
                style: TextButton.styleFrom(
                  foregroundColor: AppColors.electricBlue,
                  padding: EdgeInsets.zero,
                  visualDensity: VisualDensity.compact,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Container(
            decoration: BoxDecoration(
              color: isDark ? AppColors.darkCard : Colors.white,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(
                color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
              ),
            ),
            child: TextField(
              controller: _messageController,
              maxLines: 6,
              style: TextStyle(
                fontSize: 14,
                color: isDark ? AppColors.darkTextPrimary : AppColors.lightTextPrimary,
              ),
              decoration: const InputDecoration(
                hintText: 'Paste suspicious SMS, WhatsApp message, email body, or OTP prompt here...',
                contentPadding: EdgeInsets.all(16),
                border: InputBorder.none,
              ),
            ),
          ),
          const SizedBox(height: 16),
          Text(
            'QUICK TEST EXAMPLES (1-TAP EVALUATOR DEMO)',
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w700,
              color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
            ),
          ),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              ActionChip(
                label: const Text('⚡ Electricity Disconnection'),
                onPressed: () => _loadPresetMessage(
                  'Dear consumer, your electricity will be disconnected tonight at 9:30 PM because your previous month bill was not updated. Please immediately call power officer at +919876543210 or install http://discom-bill-update.apk to avoid blackout.',
                ),
                backgroundColor: isDark ? AppColors.darkCard : Colors.white,
                side: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.lightBorder),
              ),
              ActionChip(
                label: const Text('🏦 Bank KYC Suspended'),
                onPressed: () => _loadPresetMessage(
                  'SBI Alert: Your SBI Yono Account has been blocked today due to pending PAN card verification. Update your PAN immediately at https://sbi-kyc-reactivate.top/login to prevent permanent closure.',
                ),
                backgroundColor: isDark ? AppColors.darkCard : Colors.white,
                side: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.lightBorder),
              ),
              ActionChip(
                label: const Text('💼 Part-Time Job Telegram'),
                onPressed: () => _loadPresetMessage(
                  'Congratulations! You are selected for YouTube Video Liking Work from Home job. Earn Rs. 3,500 to Rs. 8,000 daily with instant UPI payout. Contact telegram HR @task_manager_india right now.',
                ),
                backgroundColor: isDark ? AppColors.darkCard : Colors.white,
                side: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.lightBorder),
              ),
            ],
          ),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: () => _runAnalysis('message'),
            icon: const Icon(Icons.radar_rounded),
            label: const Text(
              'ANALYZE MESSAGE THREAT LEVEL',
              style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: 0.8),
            ),
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.cyberGreen,
              foregroundColor: const Color(0xFF070B14),
              minimumSize: const Size.fromHeight(52),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              elevation: 4,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildUrlTab(bool isDark) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'SUSPICIOUS URL OR LINK',
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.1,
                  color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                ),
              ),
              TextButton.icon(
                onPressed: () => _pasteClipboard(_urlController),
                icon: const Icon(Icons.content_paste_rounded, size: 16),
                label: const Text('Paste'),
                style: TextButton.styleFrom(
                  foregroundColor: AppColors.electricBlue,
                  padding: EdgeInsets.zero,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Container(
            decoration: BoxDecoration(
              color: isDark ? AppColors.darkCard : Colors.white,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(
                color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
              ),
            ),
            child: TextField(
              controller: _urlController,
              keyboardType: TextInputType.url,
              style: TextStyle(
                fontSize: 14,
                color: isDark ? AppColors.darkTextPrimary : AppColors.lightTextPrimary,
              ),
              decoration: const InputDecoration(
                hintText: 'https://example-scam-domain.xyz/login',
                prefixIcon: Icon(Icons.link, color: AppColors.electricBlue),
                contentPadding: EdgeInsets.all(16),
                border: InputBorder.none,
              ),
            ),
          ),
          const SizedBox(height: 16),
          Text(
            'QUICK TEST SAMPLES',
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w700,
              color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
            ),
          ),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              ActionChip(
                label: const Text('🔴 http://secure-hdfc-otp-verify.top'),
                onPressed: () => _loadPresetUrl('http://secure-hdfc-otp-verify.top/netbanking'),
                backgroundColor: isDark ? AppColors.darkCard : Colors.white,
                side: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.lightBorder),
              ),
              ActionChip(
                label: const Text('🔴 http://indiapost-parcels-redelivery.org'),
                onPressed: () => _loadPresetUrl('http://indiapost-parcels-redelivery.org/track'),
                backgroundColor: isDark ? AppColors.darkCard : Colors.white,
                side: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.lightBorder),
              ),
            ],
          ),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: () => _runAnalysis('url'),
            icon: const Icon(Icons.security_rounded),
            label: const Text(
              'CHECK URL INTELLIGENCE',
              style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: 0.8),
            ),
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.electricBlue,
              foregroundColor: const Color(0xFF070B14),
              minimumSize: const Size.fromHeight(52),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              elevation: 4,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPhoneTab(bool isDark) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'SUSPICIOUS CALLER OR NUMBER',
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.1,
                  color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                ),
              ),
              TextButton.icon(
                onPressed: () => _pasteClipboard(_phoneController),
                icon: const Icon(Icons.content_paste_rounded, size: 16),
                label: const Text('Paste'),
                style: TextButton.styleFrom(
                  foregroundColor: AppColors.electricBlue,
                  padding: EdgeInsets.zero,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Container(
            decoration: BoxDecoration(
              color: isDark ? AppColors.darkCard : Colors.white,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(
                color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
              ),
            ),
            child: TextField(
              controller: _phoneController,
              keyboardType: TextInputType.phone,
              style: TextStyle(
                fontSize: 14,
                color: isDark ? AppColors.darkTextPrimary : AppColors.lightTextPrimary,
              ),
              decoration: const InputDecoration(
                hintText: '+91 98765 43210',
                prefixIcon: Icon(Icons.phone_in_talk_rounded, color: AppColors.amberAlert),
                contentPadding: EdgeInsets.all(16),
                border: InputBorder.none,
              ),
            ),
          ),
          const SizedBox(height: 16),
          Text(
            'QUICK TEST SAMPLES',
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w700,
              color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
            ),
          ),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              ActionChip(
                label: const Text('📞 +91 98765 43210 (Blackmail Syndicate)'),
                onPressed: () => _loadPresetPhone('+919876543210'),
                backgroundColor: isDark ? AppColors.darkCard : Colors.white,
                side: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.lightBorder),
              ),
              ActionChip(
                label: const Text('📞 +1 800 555 0199 (Fake Tech Support)'),
                onPressed: () => _loadPresetPhone('+18005550199'),
                backgroundColor: isDark ? AppColors.darkCard : Colors.white,
                side: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.lightBorder),
              ),
            ],
          ),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: () => _runAnalysis('phone'),
            icon: const Icon(Icons.phone_forwarded_rounded),
            label: const Text(
              'SCAN PHONE REPUTATION',
              style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: 0.8),
            ),
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.amberAlert,
              foregroundColor: const Color(0xFF070B14),
              minimumSize: const Size.fromHeight(52),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              elevation: 4,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildScreenshotTab(bool isDark) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'UPLOAD SUSPICIOUS SCREENSHOT',
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.w800,
              letterSpacing: 1.1,
              color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
            ),
          ),
          const SizedBox(height: 8),
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(24),
            decoration: BoxDecoration(
              color: isDark ? AppColors.darkCard : Colors.white,
              borderRadius: BorderRadius.circular(20),
              border: Border.all(
                color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
                style: BorderStyle.solid,
              ),
            ),
            child: Column(
              children: [
                if (_selectedImagePath != null) ...[
                  const Icon(
                    Icons.check_circle_rounded,
                    size: 52,
                    color: AppColors.cyberGreen,
                  ),
                  const SizedBox(height: 12),
                  const Text(
                    'Screenshot Attached',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    _selectedImagePath!.split('/').last.split('\\').last,
                    style: TextStyle(
                      fontSize: 12,
                      fontFamily: 'monospace',
                      color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                    ),
                  ),
                  const SizedBox(height: 16),
                  TextButton.icon(
                    onPressed: () {
                      setState(() {
                        _selectedImagePath = null;
                      });
                    },
                    icon: const Icon(Icons.delete_outline, size: 16, color: AppColors.crimsonAlert),
                    label: const Text('Remove File', style: TextStyle(color: AppColors.crimsonAlert)),
                  ),
                ] else ...[
                  Icon(
                    Icons.document_scanner_rounded,
                    size: 56,
                    color: AppColors.electricBlue.withOpacity(0.8),
                  ),
                  const SizedBox(height: 12),
                  const Text(
                    'OCR Image Intelligence',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    'Upload a screenshot of any suspicious chat, payment request, or email. The backend OCR extracts text and parses malicious tokens.',
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      fontSize: 12,
                      height: 1.4,
                      color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                    ),
                  ),
                  const SizedBox(height: 18),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      OutlinedButton.icon(
                        onPressed: () => _pickImage(ImageSource.gallery),
                        icon: const Icon(Icons.photo_library_outlined, size: 18),
                        label: const Text('Gallery'),
                        style: OutlinedButton.styleFrom(
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                        ),
                      ),
                      const SizedBox(width: 12),
                      OutlinedButton.icon(
                        onPressed: () => _pickImage(ImageSource.camera),
                        icon: const Icon(Icons.camera_alt_outlined, size: 18),
                        label: const Text('Camera'),
                        style: OutlinedButton.styleFrom(
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                        ),
                      ),
                    ],
                  ),
                ],
              ],
            ),
          ),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: () => _runAnalysis('screenshot'),
            icon: const Icon(Icons.auto_awesome_rounded),
            label: const Text(
              'EXTRACT & ANALYZE SCREENSHOT',
              style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: 0.8),
            ),
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.cyberGreen,
              foregroundColor: const Color(0xFF070B14),
              minimumSize: const Size.fromHeight(52),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              elevation: 4,
            ),
          ),
        ],
      ),
    );
  }
}
