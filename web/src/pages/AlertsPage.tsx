import React, { useState, useEffect, useCallback } from 'react';
import {
  BellRing,
  Radio,
  Sliders,
  CheckCircle2,
  AlertTriangle,
  ShieldAlert,
  Clock,
  Check,
  PhoneCall,
  ExternalLink,
  RefreshCw,
} from 'lucide-react';
import { alertService, userService } from '../services/api';
import { Alert, Notification, UserPreferences } from '../types';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';

const ALERT_CATEGORIES = [
  { id: 'upi_fraud', label: 'UPI & QR Fraud' },
  { id: 'banking_fraud', label: 'Banking & KYC Scams' },
  { id: 'phishing', label: 'Phishing & Fake Portals' },
  { id: 'electricity_bill', label: 'Electricity Bill Scams' },
  { id: 'job_scam', label: 'Job & Task Scams' },
  { id: 'courier_scam', label: 'Courier & Customs Scams' },
  { id: 'shopping_scam', label: 'E-Commerce Shopping Scams' },
  { id: 'loan_blackmail', label: 'Impersonation / Digital Arrest' },
  { id: 'investment_ponzi', label: 'Investment & Crypto Ponzi' },
  { id: 'other', label: 'Other Digital Threats' },
];

const REGIONS = ['ALL', 'Maharashtra', 'Delhi-NCR', 'Karnataka', 'Tamil Nadu', 'Telangana', 'Gujarat', 'Uttar Pradesh', 'West Bengal'];

export const AlertsPage: React.FC = () => {
  const { isAuthenticated } = useAuth();
  const { success, info, error } = useToast();

  const [activeTab, setActiveTab] = useState<'advisories' | 'subscriptions' | 'history'>('advisories');
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [sseConnected, setSseConnected] = useState<boolean>(false);
  const [regionFilter, setRegionFilter] = useState<string>('ALL');
  const [severityFilter, setSeverityFilter] = useState<string>('all');

  const [prefs, setPrefs] = useState<UserPreferences>({
    notify_email: true,
    notify_push: true,
    notify_sms: false,
    preferred_region: 'ALL',
    subscribed_categories: ['upi_fraud', 'phishing', 'electricity_bill'],
    min_severity: 'advisory',
    quiet_hours_start: '22:00',
    quiet_hours_end: '07:00',
    dark_mode: true,
  });
  const [savingPrefs, setSavingPrefs] = useState<boolean>(false);

  const loadAlertsAndNotifs = useCallback(async () => {
    setIsLoading(true);
    try {
      const alertRes = await alertService.getAlerts({
        region: regionFilter === 'ALL' ? undefined : regionFilter,
        size: 50,
      });
      setAlerts(alertRes.items || []);

      if (isAuthenticated) {
        try {
          const notifRes = await alertService.getNotifications();
          setNotifications(notifRes.items || []);
        } catch {
          setNotifications([]);
        }
        try {
          const userPrefs = await userService.getPreferences();
          setPrefs((prev) => ({ ...prev, ...userPrefs }));
        } catch {
          // Keep defaults if offline demo token
        }
      }
    } catch {
      setAlerts([]);
    } finally {
      setIsLoading(false);
    }
  }, [regionFilter, isAuthenticated]);

  useEffect(() => {
    loadAlertsAndNotifs();
  }, [loadAlertsAndNotifs]);

  // Real-time Server-Sent Events (SSE) subscription
  useEffect(() => {
    let es: EventSource | null = null;
    try {
      es = new EventSource(alertService.getStreamUrl());
      es.addEventListener('connected', () => setSseConnected(true));
      es.addEventListener('alert_published', (ev) => {
        try {
          const parsed = JSON.parse(ev.data);
          info('Live Advisory Broadcast', parsed.data?.title || 'New verified alert published.');
        } catch {
          // ignore parse error
        }
        loadAlertsAndNotifs();
      });
      es.addEventListener('alert_withdrawn', () => loadAlertsAndNotifs());
      es.onerror = () => setSseConnected(false);
    } catch {
      setSseConnected(false);
    }

    return () => {
      if (es) es.close();
    };
  }, [info, loadAlertsAndNotifs]);

  const handleToggleCategory = (catId: string) => {
    setPrefs((prev) => {
      const exists = prev.subscribed_categories.includes(catId);
      const nextCats = exists
        ? prev.subscribed_categories.filter((c) => c !== catId)
        : [...prev.subscribed_categories, catId];
      return { ...prev, subscribed_categories: nextCats };
    });
  };

  const handleSavePreferences = async () => {
    if (!isAuthenticated) {
      info('Sign In Required', 'Log in with an account to persist cloud notification preferences.');
      return;
    }
    setSavingPrefs(true);
    try {
      const updated = await userService.updatePreferences(prefs);
      setPrefs((prev) => ({ ...prev, ...updated }));
      success('Preferences Saved', 'Early warning category subscriptions and quiet hours updated.');
    } catch (err: any) {
      error('Save Failed', err?.response?.data?.detail || 'Could not persist preferences.');
    } finally {
      setSavingPrefs(false);
    }
  };

  const handleMarkRead = async (id: string) => {
    try {
      await alertService.markNotificationRead(id);
      setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
    } catch {
      // ignore offline
    }
  };

  const filteredAlerts = alerts.filter((a) => {
    if (severityFilter === 'all') return true;
    return (a.severity || a.alert_level) === severityFilter;
  });

  const severityBadge = (alert: Alert) => {
    const sev = alert.severity || alert.alert_level;
    if (sev === 'critical' || sev === 'critical_verified_threat') {
      return 'bg-rose-500/10 text-rose-400 border-rose-500/30';
    }
    if (sev === 'high_risk' || sev === 'warning' || sev === 'elevated_risk') {
      return 'bg-amber-500/10 text-amber-400 border-amber-500/30';
    }
    return 'bg-sky-500/10 text-sky-400 border-sky-500/30';
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-mono font-bold uppercase tracking-widest text-[#14B8A6]">
            Stage 7 Early Warning System
          </span>
          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white mt-1">
            Real-Time Alert Center & Subscriptions
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Verified community threat advisories, regional fraud alerts, and privacy-preserving notification preferences.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2 px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs font-mono">
            <Radio className={`w-3.5 h-3.5 ${sseConnected ? 'text-teal-400 animate-pulse' : 'text-amber-400'}`} />
            <span className={sseConnected ? 'text-teal-400 font-bold' : 'text-amber-400'}>
              {sseConnected ? 'SSE STREAM LIVE' : 'SYNC POLLING'}
            </span>
          </div>
          <button
            onClick={loadAlertsAndNotifs}
            className="p-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-500 hover:text-white transition-colors"
            title="Refresh Alerts"
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Official Indian Cybercrime Disclaimer & Helpline Strip */}
      <div className="p-4 rounded-2xl border border-rose-500/30 bg-rose-500/5 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
        <div className="flex items-start space-x-3">
          <PhoneCall className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold text-slate-900 dark:text-white">
              Official Reporting Advisory (I4C / Ministry of Home Affairs)
            </p>
            <p className="text-slate-600 dark:text-slate-300 mt-0.5">
              ScamAlert is a community early-warning intelligence platform and <strong>not</strong> an official government or police portal. If you lost money, immediately call <strong>1930</strong> during the Golden Hour and file an official complaint at{' '}
              <a href="https://cybercrime.gov.in" target="_blank" rel="noreferrer" className="text-sky-400 underline inline-flex items-center">
                cybercrime.gov.in <ExternalLink className="w-3 h-3 ml-1" />
              </a>.
            </p>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
        <button
          onClick={() => setActiveTab('advisories')}
          className={`px-4 py-2 rounded-xl text-xs font-bold flex items-center space-x-2 transition-colors ${
            activeTab === 'advisories'
              ? 'bg-[#2563EB] text-white'
              : 'text-slate-500 hover:text-slate-900 dark:hover:text-white border border-slate-200 dark:border-slate-800'
          }`}
        >
          <BellRing className="w-4 h-4" />
          <span>Verified Advisories ({alerts.length})</span>
        </button>
        <button
          onClick={() => setActiveTab('subscriptions')}
          className={`px-4 py-2 rounded-xl text-xs font-bold flex items-center space-x-2 transition-colors ${
            activeTab === 'subscriptions'
              ? 'bg-[#2563EB] text-white'
              : 'text-slate-500 hover:text-slate-900 dark:hover:text-white border border-slate-200 dark:border-slate-800'
          }`}
        >
          <Sliders className="w-4 h-4" />
          <span>Personalized Subscriptions</span>
        </button>
        <button
          onClick={() => setActiveTab('history')}
          className={`px-4 py-2 rounded-xl text-xs font-bold flex items-center space-x-2 transition-colors ${
            activeTab === 'history'
              ? 'bg-[#2563EB] text-white'
              : 'text-slate-500 hover:text-slate-900 dark:hover:text-white border border-slate-200 dark:border-slate-800'
          }`}
        >
          <Clock className="w-4 h-4" />
          <span>Notification Inbox ({notifications.filter((n) => !n.is_read).length} Unread)</span>
        </button>
      </div>

      {/* Tab 1: Active Verified Advisories */}
      {activeTab === 'advisories' && (
        <div className="space-y-4">
          <div className="flex flex-wrap gap-3 items-center justify-between">
            <div className="flex flex-wrap gap-2 items-center text-xs">
              <span className="text-slate-400 font-semibold">Region:</span>
              <select
                value={regionFilter}
                onChange={(e) => setRegionFilter(e.target.value)}
                className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-900 dark:text-white text-xs"
              >
                {REGIONS.map((r) => (
                  <option key={r} value={r}>
                    {r === 'ALL' ? 'All Regions (National)' : r}
                  </option>
                ))}
              </select>

              <span className="text-slate-400 font-semibold ml-2">Severity:</span>
              <select
                value={severityFilter}
                onChange={(e) => setSeverityFilter(e.target.value)}
                className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-900 dark:text-white text-xs"
              >
                <option value="all">All Levels</option>
                <option value="critical_verified_threat">Critical Verified Threat</option>
                <option value="high_risk">High Risk</option>
                <option value="elevated_risk">Elevated Risk</option>
                <option value="advisory">Advisory</option>
                <option value="informational">Informational</option>
              </select>
            </div>
          </div>

          {filteredAlerts.length === 0 ? (
            <div className="p-10 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/50 text-center space-y-2">
              <CheckCircle2 className="w-10 h-10 text-teal-400 mx-auto" />
              <h3 className="text-base font-bold text-slate-900 dark:text-white">No Active Verified Alerts</h3>
              <p className="text-xs text-slate-500 max-w-md mx-auto">
                There are currently no active alerts matching your filters. Emerging community reports are verified by moderators before public broadcast to prevent false alarms.
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {filteredAlerts.map((alert) => (
                <div
                  key={alert.id}
                  className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-3"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase border ${severityBadge(alert)}`}>
                      {(alert.severity || alert.alert_level).replace(/_/g, ' ')}
                    </span>
                    <span className="text-[11px] font-mono text-slate-400">
                      Region: {alert.target_region} • {new Date(alert.published_at || alert.created_at).toLocaleDateString()}
                    </span>
                  </div>

                  <h3 className="text-base font-bold text-slate-900 dark:text-white">{alert.title}</h3>
                  <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">{alert.message}</p>

                  {alert.evidence_summary && (
                    <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-[11px] text-slate-500 dark:text-slate-400">
                      <strong className="text-slate-700 dark:text-slate-200">Evidence Summary:</strong> {alert.evidence_summary}
                    </div>
                  )}

                  {alert.recommended_actions && alert.recommended_actions.length > 0 && (
                    <div className="space-y-1 pt-1">
                      <span className="text-[10px] font-mono font-bold uppercase text-[#14B8A6]">Recommended Precautions</span>
                      <ul className="space-y-1 text-xs text-slate-600 dark:text-slate-300">
                        {alert.recommended_actions.slice(0, 3).map((act, idx) => (
                          <li key={idx} className="flex items-start space-x-1.5">
                            <CheckCircle2 className="w-3.5 h-3.5 text-teal-400 shrink-0 mt-0.5" />
                            <span>{act}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <div className="pt-2 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between text-[10px] font-mono text-slate-400">
                    <span>Source: {alert.source_info || 'ScamAlert Intelligence'}</span>
                    <span>Expires: {new Date(alert.expires_at).toLocaleDateString()}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Personalized Alert Subscriptions */}
      {activeTab === 'subscriptions' && (
        <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-800 pb-4">
            <div>
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                Targeted Early Warning Preferences
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Customize fraud categories, region scope (no GPS tracking required), minimum severity, and quiet hours.
              </p>
            </div>
            <button
              onClick={handleSavePreferences}
              disabled={savingPrefs}
              className="px-4 py-2 rounded-xl bg-[#2563EB] hover:bg-blue-500 text-white text-xs font-bold transition-colors disabled:opacity-50"
            >
              {savingPrefs ? 'Saving...' : 'Save Subscription Settings'}
            </button>
          </div>

          {/* Delivery Channels */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <label className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 flex items-center justify-between cursor-pointer">
              <div>
                <p className="text-xs font-bold text-slate-900 dark:text-white">Push Alerts (FCM)</p>
                <p className="text-[11px] text-slate-500">Android & Web push warnings</p>
              </div>
              <input
                type="checkbox"
                checked={prefs.notify_push}
                onChange={(e) => setPrefs((p) => ({ ...p, notify_push: e.target.checked }))}
                className="w-4 h-4 accent-[#14B8A6]"
              />
            </label>

            <label className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 flex items-center justify-between cursor-pointer">
              <div>
                <p className="text-xs font-bold text-slate-900 dark:text-white">Email Advisories</p>
                <p className="text-[11px] text-slate-500">Critical threat digests</p>
              </div>
              <input
                type="checkbox"
                checked={prefs.notify_email}
                onChange={(e) => setPrefs((p) => ({ ...p, notify_email: e.target.checked }))}
                className="w-4 h-4 accent-[#14B8A6]"
              />
            </label>

            <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-1.5">
              <label className="text-xs font-bold text-slate-900 dark:text-white block">Preferred Region (Manual)</label>
              <select
                value={prefs.preferred_region}
                onChange={(e) => setPrefs((p) => ({ ...p, preferred_region: e.target.value }))}
                className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-xs"
              >
                {REGIONS.map((r) => (
                  <option key={r} value={r}>
                    {r === 'ALL' ? 'National (All Regions)' : r}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Severity & Quiet Hours */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-1.5">
              <label className="text-xs font-bold text-slate-900 dark:text-white block">Minimum Alert Severity</label>
              <select
                value={prefs.min_severity || 'advisory'}
                onChange={(e) => setPrefs((p) => ({ ...p, min_severity: e.target.value }))}
                className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-xs"
              >
                <option value="informational">Informational (All)</option>
                <option value="advisory">Advisory & Above</option>
                <option value="elevated_risk">Elevated Risk & Above</option>
                <option value="high_risk">High Risk & Critical Only</option>
                <option value="critical_verified_threat">Critical Verified Threats Only</option>
              </select>
            </div>

            <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-1.5">
              <label className="text-xs font-bold text-slate-900 dark:text-white block">Quiet Hours Start</label>
              <input
                type="time"
                value={prefs.quiet_hours_start || '22:00'}
                onChange={(e) => setPrefs((p) => ({ ...p, quiet_hours_start: e.target.value }))}
                className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-xs"
              />
            </div>

            <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-1.5">
              <label className="text-xs font-bold text-slate-900 dark:text-white block">Quiet Hours End</label>
              <input
                type="time"
                value={prefs.quiet_hours_end || '07:00'}
                onChange={(e) => setPrefs((p) => ({ ...p, quiet_hours_end: e.target.value }))}
                className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-xs"
              />
            </div>
          </div>

          {/* Category Subscriptions Grid */}
          <div className="space-y-3">
            <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
              Subscribed Scam Categories
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
              {ALERT_CATEGORIES.map((cat) => {
                const selected = prefs.subscribed_categories.includes(cat.id);
                return (
                  <button
                    key={cat.id}
                    type="button"
                    onClick={() => handleToggleCategory(cat.id)}
                    className={`p-3 rounded-xl border text-left text-xs flex items-center justify-between transition-all ${
                      selected
                        ? 'border-[#14B8A6] bg-teal-500/10 text-slate-900 dark:text-white font-semibold'
                        : 'border-slate-200 dark:border-slate-800 text-slate-500 hover:border-slate-600'
                    }`}
                  >
                    <span>{cat.label}</span>
                    {selected && <Check className="w-4 h-4 text-[#14B8A6]" />}
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* Tab 3: Notification Inbox */}
      {activeTab === 'history' && (
        <div className="space-y-3">
          {!isAuthenticated ? (
            <div className="p-8 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/50 text-center text-xs text-slate-400">
              Sign in to view your personalized notification inbox and read/unread history.
            </div>
          ) : notifications.length === 0 ? (
            <div className="p-8 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/50 text-center text-xs text-slate-400">
              Your notification inbox is currently empty.
            </div>
          ) : (
            notifications.map((n) => (
              <div
                key={n.id}
                className={`p-4 rounded-xl border flex items-start justify-between gap-4 ${
                  n.is_read
                    ? 'border-slate-200 dark:border-slate-800 bg-white/60 dark:bg-slate-900/40'
                    : 'border-sky-500/40 bg-sky-500/5'
                }`}
              >
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    {!n.is_read && <span className="w-2 h-2 rounded-full bg-sky-400" />}
                    <h4 className="text-xs font-bold text-slate-900 dark:text-white">{n.title}</h4>
                    <span className="text-[10px] font-mono text-slate-400">
                      {new Date(n.created_at).toLocaleString()}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 dark:text-slate-300">{n.body}</p>
                </div>
                {!n.is_read && (
                  <button
                    onClick={() => handleMarkRead(n.id)}
                    className="shrink-0 px-2.5 py-1 rounded-lg border border-slate-700 text-[11px] font-semibold text-sky-400 hover:bg-sky-500/10"
                  >
                    Mark Read
                  </button>
                )}
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
};
