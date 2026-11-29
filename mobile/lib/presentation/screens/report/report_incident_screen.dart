import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';
import '../../../core/constants/app_colors.dart';
import '../../state/auth_provider.dart';
import '../../state/reports_provider.dart';

class ReportIncidentScreen extends StatefulWidget {
  final String? initialCategory;
  final String? initialNarrative;

  const ReportIncidentScreen({
    super.key,
    this.initialCategory,
    this.initialNarrative,
  });

  @override
  State<ReportIncidentScreen> createState() => _ReportIncidentScreenState();
}

class _ReportIncidentScreenState extends State<ReportIncidentScreen> {
  final _formKey = GlobalKey<FormState>();

  late String _selectedCategory;
  late TextEditingController _titleController;
  late TextEditingController _narrativeController;
  final TextEditingController _indicatorController = TextEditingController();
  final TextEditingController _lossController = TextEditingController();

  DateTime _incidentDate = DateTime.now();
  bool _isAnonymous = true;
  String? _screenshotPath;
  bool _isSubmitting = false;

  final ImagePicker _picker = ImagePicker();

  final List<Map<String, String>> _categories = [
    {'id': 'electricity_bill', 'name': 'Electricity Bill Scam', 'icon': '⚡'},
    {'id': 'phishing', 'name': 'Bank Phishing / KYC', 'icon': '🏦'},
    {'id': 'job_fraud', 'name': 'Fake Job / Telegram Task', 'icon': '💼'},
    {'id': 'upi_fraud', 'name': 'UPI / Payment Collect Request', 'icon': '💸'},
    {'id': 'delivery_fraud', 'name': 'FedEx / IndiaPost Customs', 'icon': '📦'},
    {'id': 'loan_blackmail', 'name': 'Instant Loan Extortion', 'icon': '🚨'},
    {'id': 'investment_scam', 'name': 'Crypto / Ponzi Scheme', 'icon': '📈'},
    {'id': 'impersonation', 'name': 'Police / CBI Digital Arrest', 'icon': '👮'},
    {'id': 'other', 'name': 'Other Malicious Incident', 'icon': '⚠️'},
  ];

  @override
  void initState() {
    super.initState();
    _selectedCategory = widget.initialCategory ?? 'electricity_bill';
    if (!_categories.any((c) => c['id'] == _selectedCategory)) {
      _selectedCategory = 'electricity_bill';
    }

    _titleController = TextEditingController(
      text: widget.initialCategory != null
          ? 'Suspected ${widget.initialCategory!.replaceAll('_', ' ').toUpperCase()} Threat'
          : '',
    );
    _narrativeController = TextEditingController(text: widget.initialNarrative ?? '');
  }

  @override
  void dispose() {
    _titleController.dispose();
    _narrativeController.dispose();
    _indicatorController.dispose();
    _lossController.dispose();
    super.dispose();
  }

  Future<void> _pickImage() async {
    try {
      final XFile? image = await _picker.pickImage(
        source: ImageSource.gallery,
        maxWidth: 1920,
        maxHeight: 1920,
      );
      if (image != null) {
        setState(() {
          _screenshotPath = image.path;
        });
      }
    } catch (_) {}
  }

  Future<void> _selectDate() async {
    final picked = await showDatePicker(
      context: context,
      initialDate: _incidentDate,
      firstDate: DateTime(2023),
      lastDate: DateTime.now(),
    );
    if (picked != null) {
      setState(() {
        _incidentDate = picked;
      });
    }
  }

  Future<void> _handleSubmit() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() {
      _isSubmitting = true;
    });

    final loss = double.tryParse(_lossController.text.trim()) ?? 0.0;
    final indicators = _indicatorController.text
        .split(',')
        .map((s) => s.trim())
        .where((s) => s.isNotEmpty)
        .toList();

    final reportsProvider = context.read<ReportsProvider>();
    final isDemo = context.read<AuthProvider>().isDemoMode;
    final result = await reportsProvider.submitIncidentReport(
      title: _titleController.text.trim(),
      description: _narrativeController.text.trim(),
      scamType: _selectedCategory,
      incidentDate: DateFormat('yyyy-MM-dd').format(_incidentDate),
      financialLoss: loss,
      isAnonymous: _isAnonymous,
      extractedIndicators: indicators.map((i) => {'type': 'extracted', 'value': i}).toList(),
      isDemoMode: isDemo,
    );

    setState(() {
      _isSubmitting = false;
    });

    if (result != null && mounted) {
      _showSuccessDialog(result.id);
    } else if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            reportsProvider.errorMessage ?? 'Report submission failed. Check connection and authentication.',
          ),
          backgroundColor: AppColors.dangerRose,
        ),
      );
    }
  }

  void _showSuccessDialog(String reportId) {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (ctx) => AlertDialog(
        backgroundColor: Theme.of(context).brightness == Brightness.dark
            ? AppColors.darkCard
            : Colors.white,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: AppColors.cyberGreen.withOpacity(0.12),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.verified_rounded,
                size: 48,
                color: AppColors.cyberGreen,
              ),
            ),
            const SizedBox(height: 16),
            const Text(
              'Incident Dispatched',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 8),
            Text(
              'Thank you for safeguarding the community! Your report has been dispatched to the pgvector correlation engine.',
              textAlign: TextAlign.center,
              style: TextStyle(
                fontSize: 12,
                color: Theme.of(context).brightness == Brightness.dark
                    ? AppColors.darkTextSecondary
                    : AppColors.lightTextSecondary,
              ),
            ),
            const SizedBox(height: 12),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              decoration: BoxDecoration(
                color: Colors.black.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                'ID: $reportId',
                style: const TextStyle(fontFamily: 'monospace', fontSize: 11),
              ),
            ),
            const SizedBox(height: 20),
            ElevatedButton(
              onPressed: () {
                Navigator.of(ctx).pop();
                Navigator.of(context).pop();
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.cyberGreen,
                foregroundColor: const Color(0xFF070B14),
                minimumSize: const Size.fromHeight(44),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              ),
              child: const Text('Return to Safety Center', style: TextStyle(fontWeight: FontWeight.w700)),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.lightBackground,
      appBar: AppBar(
        title: const Text('Report Fraud Incident'),
        centerTitle: true,
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        physics: const BouncingScrollPhysics(),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Privacy / Anonymous Banner
              Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: AppColors.electricBlue.withOpacity(0.08),
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(color: AppColors.electricBlue.withOpacity(0.3)),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.privacy_tip_outlined, color: AppColors.electricBlue, size: 22),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text(
                            'DPDP Compliant & Zero-Knowledge',
                            style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w700,
                              color: AppColors.electricBlue,
                            ),
                          ),
                          Text(
                            'Personal identities are masked. Only extracted threat indicators are published to the early warning feed.',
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
              ),

              const SizedBox(height: 20),

              // Category Selector
              Text(
                'SCAM CLASSIFICATION CATEGORY',
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.1,
                  color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                ),
              ),
              const SizedBox(height: 8),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 14),
                decoration: BoxDecoration(
                  color: isDark ? AppColors.darkCard : Colors.white,
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(
                    color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
                  ),
                ),
                child: DropdownButtonHideUnderline(
                  child: DropdownButton<String>(
                    value: _selectedCategory,
                    isExpanded: true,
                    dropdownColor: isDark ? AppColors.darkCard : Colors.white,
                    items: _categories.map((cat) {
                      return DropdownMenuItem<String>(
                        value: cat['id'],
                        child: Row(
                          children: [
                            Text(cat['icon']!, style: const TextStyle(fontSize: 16)),
                            const SizedBox(width: 10),
                            Text(
                              cat['name']!,
                              style: TextStyle(
                                fontSize: 13,
                                fontWeight: FontWeight.w600,
                                color: isDark ? AppColors.darkTextPrimary : AppColors.lightTextPrimary,
                              ),
                            ),
                          ],
                        ),
                      );
                    }).toList(),
                    onChanged: (val) {
                      if (val != null) {
                        setState(() {
                          _selectedCategory = val;
                        });
                      }
                    },
                  ),
                ),
              ),

              const SizedBox(height: 18),

              // Report Title
              Text(
                'INCIDENT TITLE / SUMMARY',
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.1,
                  color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                ),
              ),
              const SizedBox(height: 8),
              TextFormField(
                controller: _titleController,
                validator: (val) => val == null || val.trim().isEmpty ? 'Title is required' : null,
                decoration: InputDecoration(
                  hintText: 'e.g. Received fake power disconnection SMS with APK link',
                  fillColor: isDark ? AppColors.darkCard : Colors.white,
                  filled: true,
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(14),
                    borderSide: BorderSide(
                      color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
                    ),
                  ),
                ),
              ),

              const SizedBox(height: 18),

              // Description / Scam narrative
              Text(
                'DETAILED NARRATIVE & MESSAGES',
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.1,
                  color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                ),
              ),
              const SizedBox(height: 8),
              TextFormField(
                controller: _narrativeController,
                maxLines: 5,
                validator: (val) => val == null || val.trim().isEmpty ? 'Please describe what happened' : null,
                decoration: InputDecoration(
                  hintText: 'Paste the exact text of the message, call conversation, or instructions received...',
                  fillColor: isDark ? AppColors.darkCard : Colors.white,
                  filled: true,
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(14),
                    borderSide: BorderSide(
                      color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
                    ),
                  ),
                ),
              ),

              const SizedBox(height: 18),

              // Suspect Indicators
              Text(
                'SUSPECT INDICATORS (IOCs - COMMA SEPARATED)',
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 1.1,
                  color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                ),
              ),
              const SizedBox(height: 8),
              TextFormField(
                controller: _indicatorController,
                decoration: InputDecoration(
                  hintText: 'e.g. +919876543210, http://fake-power.in, fraudster@upi',
                  prefixIcon: const Icon(Icons.fingerprint_rounded, color: AppColors.electricBlue),
                  fillColor: isDark ? AppColors.darkCard : Colors.white,
                  filled: true,
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(14),
                    borderSide: BorderSide(
                      color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
                    ),
                  ),
                ),
              ),

              const SizedBox(height: 18),

              // Financial loss & Date Row
              Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'FINANCIAL LOSS (₹)',
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w800,
                            letterSpacing: 1.1,
                            color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                          ),
                        ),
                        const SizedBox(height: 8),
                        TextFormField(
                          controller: _lossController,
                          keyboardType: TextInputType.number,
                          decoration: InputDecoration(
                            hintText: '0 (If none)',
                            prefixIcon: const Icon(Icons.currency_rupee_rounded, size: 18),
                            fillColor: isDark ? AppColors.darkCard : Colors.white,
                            filled: true,
                            border: OutlineInputBorder(
                              borderRadius: BorderRadius.circular(14),
                              borderSide: BorderSide(
                                color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'INCIDENT DATE',
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w800,
                            letterSpacing: 1.1,
                            color: isDark ? AppColors.darkTextSecondary : AppColors.lightTextSecondary,
                          ),
                        ),
                        const SizedBox(height: 8),
                        InkWell(
                          onTap: _selectDate,
                          borderRadius: BorderRadius.circular(14),
                          child: Container(
                            height: 56,
                            padding: const EdgeInsets.symmetric(horizontal: 14),
                            decoration: BoxDecoration(
                              color: isDark ? AppColors.darkCard : Colors.white,
                              borderRadius: BorderRadius.circular(14),
                              border: Border.all(
                                color: isDark ? AppColors.darkBorder : AppColors.lightBorder,
                              ),
                            ),
                            child: Row(
                              children: [
                                const Icon(Icons.calendar_today_rounded, size: 18, color: AppColors.cyberGreen),
                                const SizedBox(width: 8),
                                Text(
                                  DateFormat('dd MMM yyyy').format(_incidentDate),
                                  style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
                                ),
                              ],
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),

              const SizedBox(height: 18),

              // Screenshot Attachment
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: _pickImage,
                      icon: const Icon(Icons.attach_file_rounded),
                      label: Text(
                        _screenshotPath == null ? 'Attach Screenshot' : 'Image Attached',
                      ),
                      style: OutlinedButton.styleFrom(
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                        minimumSize: const Size.fromHeight(48),
                        side: BorderSide(
                          color: _screenshotPath == null
                              ? (isDark ? AppColors.darkBorder : AppColors.lightBorder)
                              : AppColors.cyberGreen,
                        ),
                      ),
                    ),
                  ),
                ],
              ),

              const SizedBox(height: 14),

              // Anonymous submission switch
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                value: _isAnonymous,
                activeColor: AppColors.cyberGreen,
                title: const Text(
                  'Submit Anonymously',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
                ),
                subtitle: const Text(
                  'Hides your username & contact details from community view.',
                  style: TextStyle(fontSize: 11),
                ),
                onChanged: (val) {
                  setState(() {
                    _isAnonymous = val;
                  });
                },
              ),

              const SizedBox(height: 24),

              // Submit button
              ElevatedButton.icon(
                onPressed: _isSubmitting ? null : _handleSubmit,
                icon: _isSubmitting
                    ? const SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(strokeWidth: 2, color: Colors.black),
                      )
                    : const Icon(Icons.send_rounded),
                label: Text(
                  _isSubmitting ? 'DISPATCHING INCIDENT...' : 'SUBMIT FRAUD REPORT',
                  style: const TextStyle(fontWeight: FontWeight.w800, letterSpacing: 0.8),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppColors.crimsonAlert,
                  foregroundColor: Colors.white,
                  minimumSize: const Size.fromHeight(54),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                  elevation: 4,
                ),
              ),
              const SizedBox(height: 24),
            ],
          ),
        ),
      ),
    );
  }
}
