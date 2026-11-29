/**
 * ScamAlert TypeScript Domain Models and UI State Types
 */

export type ScamType =
  | 'phishing'
  | 'upi_fraud'
  | 'job_scam'
  | 'investment_ponzi'
  | 'loan_blackmail'
  | 'tech_support'
  | 'lottery_gift'
  | 'electricity_bill'
  | 'other';

export type ReportStatus = 'submitted' | 'under_review' | 'verified' | 'rejected' | 'resolved';

export type UrgencyLevel = 'low' | 'medium' | 'high' | 'critical';

export type RiskVerdict = 'BENIGN' | 'CAUTION' | 'SUSPICIOUS' | 'CRITICAL_THREAT' | 'INCONCLUSIVE';

export type UserRole = 'user' | 'moderator' | 'admin';

export interface User {
  id: string;
  email: string;
  full_name: string;
  phone_number?: string | null;
  role: UserRole;
  reputation_score: number;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface Indicator {
  id: string;
  indicator_type: 'phone' | 'upi_id' | 'url' | 'domain' | 'apk_hash' | 'telegram_handle' | 'email';
  masked_value: string;
  threat_score: number;
  occurrences_count: number;
}

export interface Report {
  id: string;
  reporter_id?: string | null;
  title: string;
  description: string;
  scam_type: ScamType;
  urgency_level: UrgencyLevel;
  financial_loss: number;
  currency: string;
  incident_date: string;
  status: ReportStatus;
  composite_risk_score: number;
  confidence_score: number;
  is_anonymous: boolean;
  evidence_url?: string | null;
  indicators: Indicator[];
  created_at: string;
  updated_at: string;
}

export interface ExplainabilityFactor {
  factor: string;
  impact: string;
  description: string;
}

export interface AnalysisResponse {
  id: string;
  analysis_type: 'message' | 'url' | 'phone' | 'screenshot';
  input_target?: string | null;
  risk_score: number;
  risk_verdict: RiskVerdict;
  classification_label?: string;
  primary_category: ScamType;
  confidence: number;
  confidence_disclaimer?: string;
  evidence_completeness?: string;
  evidence_sources?: string[];
  model_version: string;
  explainability_factors: ExplainabilityFactor[];
  recommended_actions: string[];
  extracted_indicators: Array<{
    indicator_type: string;
    raw_value: string;
    normalized_value: string;
    masked_value: string;
  }>;
  created_at: string;
}

export interface Campaign {
  id: string;
  title: string;
  description: string;
  primary_category: ScamType;
  severity: UrgencyLevel;
  total_reports_count: number;
  total_financial_loss: number;
  status: 'active' | 'contained' | 'dormant' | 'archived';
  indicators_summary: Array<{
    type: string;
    value: string;
    threat: number;
  }>;
  first_detected_at: string;
  last_active_at: string;
  created_at: string;
}

export interface CampaignDetail extends Campaign {
  linked_report_ids: string[];
}

export interface GraphNodeData {
  id: string;
  label: string;
  type: string;
  riskScore: number;
  occurrences?: number;
  amount?: string;
  status?: string;
}

export interface GraphNode {
  data: GraphNodeData;
}

export interface GraphEdgeData {
  id: string;
  source: string;
  target: string;
  label: string;
  weight: number;
}

export interface GraphEdge {
  data: GraphEdgeData;
}

export interface CampaignGraphData {
  campaign_id: string;
  title: string;
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export type AlertSeverity =
  | 'informational'
  | 'advisory'
  | 'elevated_risk'
  | 'high_risk'
  | 'critical_verified_threat';

export type AlertLifecycleStatus =
  | 'draft'
  | 'pending_verification'
  | 'approved'
  | 'published'
  | 'updated'
  | 'expired'
  | 'withdrawn';

export interface Alert {
  id: string;
  campaign_id?: string | null;
  title: string;
  alert_level: 'info' | 'warning' | 'critical';
  severity?: AlertSeverity;
  lifecycle_status?: AlertLifecycleStatus;
  category: ScamType | string;
  target_region: string;
  message: string;
  evidence_summary?: string | null;
  recommended_actions?: string[];
  source_info?: string;
  indicators_preview: Array<{
    type?: string;
    indicator_type?: string;
    value: string;
  }>;
  is_active: boolean;
  approved_by?: string | null;
  published_at?: string | null;
  expires_at: string;
  updated_at?: string | null;
  created_at: string;
}

export interface Notification {
  id: string;
  user_id?: string | null;
  alert_id?: string | null;
  title: string;
  body: string;
  notification_type: 'alert' | 'report_update' | 'security' | 'system';
  is_read: boolean;
  data_payload: Record<string, any>;
  created_at: string;
}

export interface UserPreferences {
  notify_email: boolean;
  notify_push: boolean;
  notify_sms: boolean;
  preferred_region: string;
  subscribed_categories: string[];
  min_severity?: string;
  quiet_hours_start?: string | null;
  quiet_hours_end?: string | null;
  dark_mode: boolean;
}

export interface AdminOverview {
  total_users: number;
  total_reports: number;
  total_verified_scams: number;
  active_campaigns: number;
  total_financial_loss_reported: number;
  unreviewed_reports_count: number;
}

export interface AdminAnalytics {
  reports_by_scam_type: Record<string, number>;
  reports_by_status: Record<string, number>;
  top_threat_indicators_count: number;
  active_alerts_count: number;
  monthly_loss_aggregation: Array<{
    month: string;
    amount: number;
  }>;
  ml_metrics?: Record<string, any>;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  total_pages: number;
  has_next: boolean;
  has_prev: boolean;
}
