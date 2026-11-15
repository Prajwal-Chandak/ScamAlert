import { Campaign, Alert, Indicator } from '../types';

export interface GraphNode {
  data: {
    id: string;
    label: string;
    type: 'campaign' | 'phone' | 'upi' | 'domain' | 'apk' | 'victim_cluster' | 'mule_account';
    riskScore: number;
    occurrences?: number;
    amount?: string;
    status?: string;
  };
}

export interface GraphEdge {
  data: {
    id: string;
    source: string;
    target: string;
    label: string;
    weight: number;
  };
}

export const SAMPLE_CAMPAIGNS: Campaign[] = [
  {
    id: 'camp_electricity_bill_2026',
    title: 'Operation BijliVani – Fake Power Cut SMS Threat',
    description: 'Mass SMS phishing surge claiming electricity disconnection tonight at 9:30 PM due to unpaid previous month bill. Targets state DISCOM consumers with malicious APK droppers and fake payment portals.',
    primary_category: 'electricity_bill',
    severity: 'critical',
    total_reports_count: 342,
    total_financial_loss: 1845000,
    status: 'active',
    indicators_summary: [
      { type: 'phone', value: '+91 98765 43210', threat: 96 },
      { type: 'domain', value: 'm-bijlibill-discom.info', threat: 99 },
      { type: 'upi_id', value: 'quickpay.discom@ybl', threat: 92 },
      { type: 'apk_hash', value: 'e3b0c44298fc1c149afbf4c8996fb924', threat: 98 },
    ],
    first_detected_at: '2026-11-01T04:20:00Z',
    last_active_at: '2026-11-15T10:14:00Z',
    created_at: '2026-11-01T05:00:00Z',
  },
  {
    id: 'camp_digital_arrest_cbix',
    title: 'Digital Arrest Cyber Extortion Syndicate',
    description: 'Impersonation of CBI / Mumbai Cyber Cell via Skype and WhatsApp video calls. Perpetrators show forged summons and fake police backdrop, threatening immediate arrest unless funds transferred to "RBI verification accounts".',
    primary_category: 'loan_blackmail',
    severity: 'critical',
    total_reports_count: 189,
    total_financial_loss: 7420000,
    status: 'active',
    indicators_summary: [
      { type: 'phone', value: '+91 88200 11223', threat: 99 },
      { type: 'upi_id', value: 'rbi.verification.sec@icici', threat: 98 },
      { type: 'telegram_handle', value: '@cbicell_helpline_officer', threat: 95 },
    ],
    first_detected_at: '2026-10-18T08:12:00Z',
    last_active_at: '2026-11-15T12:00:00Z',
    created_at: '2026-10-18T09:00:00Z',
  },
  {
    id: 'camp_part_time_job_telegram',
    title: 'Telegram YouTube Video Like / Rating Job Scam',
    description: 'Work-from-home lure offering Rs. 2,500-5,000/day for liking YouTube videos. Users lured to VIP prepaid tasks requiring upfront deposits to unlock earned commissions.',
    primary_category: 'job_scam',
    severity: 'high',
    total_reports_count: 512,
    total_financial_loss: 4320000,
    status: 'active',
    indicators_summary: [
      { type: 'telegram_handle', value: '@global_freelance_hr7', threat: 91 },
      { type: 'domain', value: 'globaltask-earn-vip.cc', threat: 94 },
      { type: 'upi_id', value: 'merchant.payin@paytm', threat: 89 },
    ],
    first_detected_at: '2026-09-24T11:00:00Z',
    last_active_at: '2026-11-14T21:45:00Z',
    created_at: '2026-09-24T12:00:00Z',
  },
  {
    id: 'camp_instant_loan_harassment',
    title: 'Predatory Instant Loan APK Extortion Ring',
    description: 'Unlicensed loan applications requesting full gallery and contact permissions. Victims face morphed images and harassment calls to friends within 4 days of loan disbursement.',
    primary_category: 'loan_blackmail',
    severity: 'critical',
    total_reports_count: 278,
    total_financial_loss: 980000,
    status: 'contained',
    indicators_summary: [
      { type: 'apk_hash', value: '7d793037a0760186574b0282f2f435e7', threat: 97 },
      { type: 'phone', value: '+91 79012 34567', threat: 93 },
    ],
    first_detected_at: '2026-08-10T14:15:00Z',
    last_active_at: '2026-11-08T18:20:00Z',
    created_at: '2026-08-10T15:00:00Z',
  },
];

export const SAMPLE_INDICATORS: Indicator[] = [
  { id: 'ind_1', indicator_type: 'domain', masked_value: 'm-bijli***.info', threat_score: 99, occurrences_count: 342 },
  { id: 'ind_2', indicator_type: 'upi_id', masked_value: 'quick***@ybl', threat_score: 92, occurrences_count: 184 },
  { id: 'ind_3', indicator_type: 'phone', masked_value: '+91 98765 ***10', threat_score: 96, occurrences_count: 228 },
  { id: 'ind_4', indicator_type: 'telegram_handle', masked_value: '@cbicell***_officer', threat_score: 95, occurrences_count: 89 },
  { id: 'ind_5', indicator_type: 'upi_id', masked_value: 'rbi.veri***@icici', threat_score: 98, occurrences_count: 147 },
  { id: 'ind_6', indicator_type: 'domain', masked_value: 'globaltask-earn***.cc', threat_score: 94, occurrences_count: 310 },
  { id: 'ind_7', indicator_type: 'apk_hash', masked_value: 'e3b0c442...9fb924', threat_score: 98, occurrences_count: 412 },
  { id: 'ind_8', indicator_type: 'phone', masked_value: '+91 88200 ***23', threat_score: 99, occurrences_count: 176 },
];

export const SAMPLE_ALERTS: Alert[] = [
  {
    id: 'alt_1',
    title: 'Critical Discom Phishing Warning – Multiple States',
    alert_level: 'critical',
    category: 'electricity_bill',
    target_region: 'National / Tier 1-2 Cities',
    message: 'Fraudulent SMS stating "Dear customer, your electricity power will be disconnected at 9:30 PM due to unpaid bill" is actively spreading. Do NOT click links or call the numbers given.',
    indicators_preview: [
      { type: 'domain', value: 'm-bijlibill-discom.info' },
      { type: 'phone', value: '+91 98765 43210' },
    ],
    is_active: true,
    expires_at: '2026-11-20T23:59:59Z',
    created_at: '2026-11-15T06:00:00Z',
  },
  {
    id: 'alt_2',
    title: 'Advisory: Fake Police/CBI Video Calls on WhatsApp',
    alert_level: 'warning',
    category: 'loan_blackmail',
    target_region: 'Maharashtra, Delhi-NCR, Karnataka',
    message: 'No law enforcement authority conducts interrogation or demands security deposits over video calls. Hang up and report immediately.',
    indicators_preview: [
      { type: 'upi_id', value: 'rbi.verification.sec@icici' },
    ],
    is_active: true,
    expires_at: '2026-11-22T23:59:59Z',
    created_at: '2026-11-14T14:30:00Z',
  },
];

export const SAMPLE_GRAPH_ELEMENTS = {
  nodes: [
    { data: { id: 'c1', label: 'Operation BijliVani (Campaign)', type: 'campaign', riskScore: 98, amount: '₹18.45 Lakhs', status: 'Active' } },
    { data: { id: 'ph1', label: '+91 98765 43210', type: 'phone', riskScore: 96, occurrences: 228 } },
    { data: { id: 'ph2', label: '+91 98765 99887', type: 'phone', riskScore: 89, occurrences: 64 } },
    { data: { id: 'dom1', label: 'm-bijlibill-discom.info', type: 'domain', riskScore: 99, occurrences: 342 } },
    { data: { id: 'dom2', label: 'discom-support-bill.top', type: 'domain', riskScore: 95, occurrences: 112 } },
    { data: { id: 'apk1', label: 'DiscomSuvidha.apk', type: 'apk', riskScore: 98, occurrences: 412 } },
    { data: { id: 'upi1', label: 'quickpay.discom@ybl', type: 'upi', riskScore: 92, occurrences: 184 } },
    { data: { id: 'mule1', label: 'Mule A/C: 4098223199 (SBI Jamtara)', type: 'mule_account', riskScore: 97, occurrences: 56 } },
    { data: { id: 'vc1', label: 'Consumer Cluster (Delhi / UP)', type: 'victim_cluster', riskScore: 78, occurrences: 198 } },
    { data: { id: 'vc2', label: 'Consumer Cluster (Maharashtra)', type: 'victim_cluster', riskScore: 84, occurrences: 144 } },
  ],
  edges: [
    { data: { id: 'e1', source: 'c1', target: 'dom1', label: 'Hosts Phishing', weight: 3 } },
    { data: { id: 'e2', source: 'c1', target: 'dom2', label: 'Mirror Domain', weight: 2 } },
    { data: { id: 'e3', source: 'dom1', target: 'apk1', label: 'Distributes Dropper', weight: 4 } },
    { data: { id: 'e4', source: 'c1', target: 'ph1', label: 'SMS Blast Origin', weight: 3 } },
    { data: { id: 'e5', source: 'c1', target: 'ph2', label: 'IVR Hotline', weight: 2 } },
    { data: { id: 'e6', source: 'apk1', target: 'upi1', label: 'Embedded UPI Intent', weight: 4 } },
    { data: { id: 'e7', source: 'upi1', target: 'mule1', label: 'Auto-Routed Payout', weight: 5 } },
    { data: { id: 'e8', source: 'ph1', target: 'vc1', label: 'Broadcast Vector', weight: 3 } },
    { data: { id: 'e9', source: 'ph2', target: 'vc2', label: 'Broadcast Vector', weight: 3 } },
  ],
};

// ML Model Metrics for Admin Dashboard (Inspired by user references 3 & 5)
export const SAMPLE_ML_METRICS = {
  model_name: 'ScamAlert-MultiModal-v2.4',
  base_architecture: 'MiniLM-L6-v2 + DistilRoBERTa + XGBoost Ensemble',
  trained_samples: 48620,
  last_retrained: '2026-11-12T03:00:00Z',
  accuracy: 0.964,
  f1_score: 0.958,
  precision: 0.962,
  recall: 0.954,
  roc_auc: 0.988,
  latency_ms: 38.4,
  confusion_matrix: [
    { label: 'Benign (Actual)', Benign: 1420, Phishing: 28, UPI_Fraud: 14, Extortion: 8 },
    { label: 'Phishing (Actual)', Benign: 19, Phishing: 1890, UPI_Fraud: 31, Extortion: 10 },
    { label: 'UPI Fraud (Actual)', Benign: 11, Phishing: 24, UPI_Fraud: 1540, Extortion: 15 },
    { label: 'Extortion (Actual)', Benign: 6, Phishing: 12, UPI_Fraud: 18, Extortion: 980 },
  ],
  roc_curve: [
    { fpr: 0.00, tpr: 0.00 },
    { fpr: 0.02, tpr: 0.82 },
    { fpr: 0.04, tpr: 0.91 },
    { fpr: 0.08, tpr: 0.96 },
    { fpr: 0.12, tpr: 0.98 },
    { fpr: 0.20, tpr: 0.99 },
    { fpr: 0.50, tpr: 0.995 },
    { fpr: 1.00, tpr: 1.00 },
  ],
  category_distribution: [
    { name: 'Phishing URLs & SMS', count: 1240, color: '#38bdf8' },
    { name: 'UPI & Payment Gateway', count: 980, color: '#f59e0b' },
    { name: 'Digital Arrest / Extortion', count: 720, color: '#f43f5e' },
    { name: 'Job & Task Investment', count: 640, color: '#a855f7' },
    { name: 'Electricity Bill SMS', count: 520, color: '#14b8a6' },
  ],
  incident_velocity: [
    { date: 'Nov 09', count: 84, loss: 420000 },
    { date: 'Nov 10', count: 112, loss: 680000 },
    { date: 'Nov 11', count: 145, loss: 890000 },
    { date: 'Nov 12', count: 178, loss: 1140000 },
    { date: 'Nov 13', count: 210, loss: 1420000 },
    { date: 'Nov 14', count: 265, loss: 1980000 },
    { date: 'Nov 15', count: 192, loss: 1350000 },
  ],
};
