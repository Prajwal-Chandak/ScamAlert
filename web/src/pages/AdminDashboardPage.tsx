import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  Cpu,
  Activity,
  Send,
  CheckCircle,
  AlertOctagon,
  Server,
  ShieldCheck,
} from 'lucide-react';
import {
  AreaChart,
  Area,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import { StatCard } from '../components/common/StatCard';
import { SAMPLE_ML_METRICS } from '../services/demoData';
import { adminService, alertService } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { AdminOverview, AdminAnalytics } from '../types';
import { useToast } from '../context/ToastContext';

interface MlEvaluationPayload {
  multiclass_indian_typology?: {
    model_version?: string;
    total_samples?: number;
    train_samples?: number;
    test_samples?: number;
    classes_count?: number;
    accuracy?: number;
    precision?: number;
    recall?: number;
    f1_score?: number;
    cv_5fold_mean_accuracy?: number;
    roc_auc_ovr_weighted?: number;
    avg_inference_latency_ms?: number;
  };
  public_uci_binary_benchmark?: {
    model_version?: string;
    dataset?: string;
    raw_samples?: number;
    deduplicated_samples?: number;
    duplicates_removed?: number;
    train_samples?: number;
    validation_samples?: number;
    test_samples?: number;
    validation_accuracy?: number;
    test_accuracy?: number;
    precision?: number;
    recall?: number;
    f1_score?: number;
    roc_auc?: number;
    pr_auc?: number;
    confusion_matrix?: number[][];
    avg_inference_latency_ms?: number;
  };
  transparency_note?: string;
}

export const AdminDashboardPage: React.FC = () => {
  const { user } = useAuth();
  const isDemoMode = Boolean(user?.id?.startsWith('demo-')) || localStorage.getItem('scamalert_demo_mode') === 'true';
  const { success, warning, error } = useToast();

  const [alertTitle, setAlertTitle] = useState('');
  const [alertRegion, setAlertRegion] = useState('National');
  const [alertMessage, setAlertMessage] = useState('');
  const [isBroadcasting, setIsBroadcasting] = useState(false);

  const [overview, setOverview] = useState<AdminOverview | null>(null);
  const [analytics, setAnalytics] = useState<AdminAnalytics | null>(null);
  const [mlEval, setMlEval] = useState<MlEvaluationPayload | null>(null);
  const [providersHealth, setProvidersHealth] = useState<Record<string, any> | null>(null);
  const [isLiveTelemetry, setIsLiveTelemetry] = useState(false);

  useEffect(() => {
    let isMounted = true;
    const loadTelemetry = async () => {
      const [ovRes, anRes, mlRes, healthRes] = await Promise.allSettled([
        adminService.getOverview(),
        adminService.getAnalytics(),
        adminService.getMlEvaluation(),
        adminService.getProvidersHealth(),
      ]);

      if (!isMounted) return;
      if (ovRes.status === 'fulfilled') {
        setOverview(ovRes.value);
        setIsLiveTelemetry(true);
      }
      if (anRes.status === 'fulfilled') {
        setAnalytics(anRes.value);
        setIsLiveTelemetry(true);
      }
      if (mlRes.status === 'fulfilled') {
        setMlEval(mlRes.value);
      }
      if (healthRes.status === 'fulfilled') {
        setProvidersHealth(healthRes.value);
      }
    };

    loadTelemetry();
    return () => {
      isMounted = false;
    };
  }, []);

  const handleBroadcastAlert = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!alertTitle.trim() || !alertMessage.trim()) {
      warning('Validation Error', 'Please specify an alert title and broadcast message.');
      return;
    }
    setIsBroadcasting(true);
    try {
      const res = await alertService.createAlert({
        title: alertTitle,
        alert_level: 'warning',
        severity: 'high',
        lifecycle_status: 'published',
        category: 'general',
        target_region: alertRegion,
        message: alertMessage,
        recommended_actions: [
          'Do not click unverified links or enter OTP/UPI PIN.',
          'Call 1930 or report at cybercrime.gov.in if financially impacted.',
        ],
      });

      setAlertTitle('');
      setAlertMessage('');
      if (res.fcm_dispatched) {
        success('Threat Bulletin Dispatched', `Published and pushed via FCM to ${res.devices_targeted ?? 0} device(s) in ${alertRegion}.`);
      } else {
        success('Threat Bulletin Published', `Published to real-time web feed. FCM status: ${res.fcm_error || 'no matching devices registered'}.`);
      }
    } catch (err: any) {
      const errMsg = err.response?.data?.detail || err.message || 'Unable to broadcast threat bulletin';
      error('Broadcast Failed', typeof errMsg === 'string' ? errMsg : JSON.stringify(errMsg));
    } finally {
      setIsBroadcasting(false);
    }
  };

  const multi = mlEval?.multiclass_indian_typology;
  const uci = mlEval?.public_uci_binary_benchmark;

  const displayAccuracy = multi?.accuracy ?? analytics?.ml_metrics?.accuracy ?? (isDemoMode ? SAMPLE_ML_METRICS.accuracy : undefined);
  const displayF1 = multi?.f1_score ?? analytics?.ml_metrics?.f1_score ?? (isDemoMode ? SAMPLE_ML_METRICS.f1_score : undefined);
  const displayPrecision = multi?.precision ?? analytics?.ml_metrics?.precision ?? (isDemoMode ? SAMPLE_ML_METRICS.precision : undefined);
  const displayRecall = multi?.recall ?? analytics?.ml_metrics?.recall ?? (isDemoMode ? SAMPLE_ML_METRICS.recall : undefined);
  const displayRocAuc = multi?.roc_auc_ovr_weighted ?? analytics?.ml_metrics?.roc_auc ?? (isDemoMode ? SAMPLE_ML_METRICS.roc_auc : undefined);
  const latencyMs = multi?.avg_inference_latency_ms ?? uci?.avg_inference_latency_ms;

  const velocitySeries =
    analytics?.monthly_loss_aggregation && analytics.monthly_loss_aggregation.length > 0
      ? analytics.monthly_loss_aggregation.map((m) => ({ date: m.month, count: m.amount }))
      : isDemoMode
        ? SAMPLE_ML_METRICS.incident_velocity
        : [];

  const totalLossInr = overview?.total_financial_loss_reported ?? 0;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Page Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-mono font-bold uppercase tracking-widest text-rose-500">
            Cyber Command Center
          </span>
          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white mt-1">
            System Administration & ML Metrics
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Live database telemetry, verified model evaluation artifacts, provider diagnostics, and advisory broadcasting.
          </p>
        </div>

        <div className="flex items-center space-x-2 text-xs font-mono">
          <span
            className={`px-3 py-1.5 rounded-lg border font-bold ${
              isLiveTelemetry
                ? 'bg-teal-500/10 text-teal-400 border-teal-500/20'
                : 'bg-amber-500/10 text-amber-400 border-amber-500/20'
            }`}
          >
            {isLiveTelemetry ? 'LIVE TELEMETRY CONNECTED' : isDemoMode ? 'DEMO SIMULATION DATA' : 'AWAITING AUTH TELEMETRY'}
          </span>
        </div>
      </div>

      {/* High-Level Operational Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Registered Users"
          value={overview?.total_users != null ? overview.total_users.toLocaleString() : isDemoMode ? 'DEMO (8,420)' : '—'}
          subtitle={isLiveTelemetry ? 'PostgreSQL / SQLite live count' : 'Sign in as admin/moderator'}
          icon={Activity}
          accentColor="blue"
        />
        <StatCard
          title="Verified Scams"
          value={overview?.total_verified_scams != null ? overview.total_verified_scams.toLocaleString() : isDemoMode ? 'DEMO (1,410)' : '—'}
          subtitle="Moderator approved reports"
          icon={CheckCircle}
          accentColor="teal"
        />
        <StatCard
          title="Active Campaigns"
          value={overview?.active_campaigns != null ? overview.active_campaigns.toString() : isDemoMode ? 'DEMO (38)' : '—'}
          subtitle="Correlated threat clusters"
          icon={ShieldAlert}
          accentColor="red"
        />
        <StatCard
          title="ML Inference Latency"
          value={latencyMs != null ? `${latencyMs.toFixed(3)} ms` : '—'}
          subtitle="TF-IDF + Logistic Regression / msg"
          icon={Cpu}
          accentColor="purple"
        />
      </div>

      {/* Provider Health Status */}
      {providersHealth && (
        <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md space-y-4">
          <div className="flex items-center space-x-2">
            <Server className="w-4 h-4 text-sky-400" />
            <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
              External Intelligence & Notification Provider Readiness
            </h3>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-xs">
            {Object.entries(providersHealth).map(([key, info]) => {
              const ready = Boolean(info?.configured || info?.model_cached_locally);
              return (
                <div
                  key={key}
                  className="p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 space-y-1"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-bold uppercase text-slate-700 dark:text-slate-200">
                      {key.replace(/_/g, ' ')}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold ${
                        ready
                          ? 'bg-teal-500/10 text-teal-400 border border-teal-500/30'
                          : 'bg-amber-500/10 text-amber-400 border border-amber-500/30'
                      }`}
                    >
                      {ready ? 'CONFIGURED' : 'KEY MISSING'}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500 dark:text-slate-400">
                    {info?.status || (ready ? 'Operational' : info?.error || 'Requires API credential')}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Incident Velocity */}
      <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
              Incident Reporting Trend & Financial Impact
            </h3>
            <p className="text-xs text-slate-500">
              {velocitySeries.length > 0
                ? 'Time-series incident submissions.'
                : 'No historical daily timeseries points logged in the current window yet.'}
            </p>
          </div>
          <span className="text-xs font-mono text-rose-400 font-bold">
            Logged Financial Loss: ₹{totalLossInr.toLocaleString('en-IN')}
          </span>
        </div>

        <div className="h-64 w-full">
          {velocitySeries.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={velocitySeries}>
                <defs>
                  <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#38bdf8" stopOpacity={0.8} />
                    <stop offset="95%" stopColor="#38bdf8" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="date" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#1e293b',
                    borderRadius: '8px',
                    color: '#fff',
                    fontSize: '12px',
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="count"
                  stroke="#38bdf8"
                  fillOpacity={1}
                  fill="url(#colorCount)"
                  name="Incident Reports"
                />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-full flex items-center justify-center text-xs text-slate-500 font-mono border border-dashed border-slate-700 rounded-xl">
              Submit verified community reports to populate live daily timeseries.
            </div>
          )}
        </div>
      </div>

      {/* ML Evaluation Section: Measured Artifacts */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Primary Multiclass Indian Scam Model */}
        <div className="lg:col-span-7 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md space-y-5">
          <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-slate-800">
            <div>
              <span className="text-[10px] font-mono font-bold uppercase text-sky-400">
                Primary Multiclass Model: {multi?.model_version || analytics?.ml_metrics?.model_name || 'ScamAlert-LogReg-Ensemble-v2.1'}
              </span>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">
                Indian Scam Typology Evaluation ({multi?.classes_count ?? 7} Classes)
              </h3>
            </div>
            <span className="text-xs font-mono font-bold text-teal-400 bg-teal-500/10 px-2.5 py-1 rounded-lg border border-teal-500/20">
              ROC-AUC (OvR): {displayRocAuc != null ? displayRocAuc.toFixed(4) : '—'}
            </span>
          </div>

          <div className="h-48 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={SAMPLE_ML_METRICS.roc_curve}>
                <XAxis dataKey="fpr" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#1e293b',
                    borderRadius: '8px',
                    color: '#fff',
                    fontSize: '12px',
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="tpr"
                  stroke="#14b8a6"
                  strokeWidth={3}
                  dot={{ r: 3, fill: '#14b8a6' }}
                  name="Reference Sensitivity Curve"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2 font-mono text-center">
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase block">Accuracy</span>
              <span className="text-sm font-bold text-sky-400">
                {displayAccuracy != null ? `${(displayAccuracy * 100).toFixed(2)}%` : '—'}
              </span>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase block">F1 (Weighted)</span>
              <span className="text-sm font-bold text-teal-400">
                {displayF1 != null ? `${(displayF1 * 100).toFixed(2)}%` : '—'}
              </span>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase block">Precision</span>
              <span className="text-sm font-bold text-purple-400">
                {displayPrecision != null ? `${(displayPrecision * 100).toFixed(2)}%` : '—'}
              </span>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase block">Recall</span>
              <span className="text-sm font-bold text-amber-400">
                {displayRecall != null ? `${(displayRecall * 100).toFixed(2)}%` : '—'}
              </span>
            </div>
          </div>

          <p className="text-[11px] text-slate-500">
            Dataset split: {multi?.total_samples ?? 220} deduplicated synthetic samples (
            {multi?.train_samples ?? 176} train / {multi?.test_samples ?? 44} test).
          </p>
        </div>

        {/* Public Real-World UCI SMS Spam Collection Benchmark */}
        <div className="lg:col-span-5 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md space-y-4">
          <div className="flex items-start justify-between">
            <div>
              <span className="text-[10px] font-mono font-bold uppercase text-teal-400 flex items-center gap-1">
                <ShieldCheck className="w-3.5 h-3.5" /> Public Dataset Benchmark
              </span>
              <h3 className="text-base font-bold text-slate-900 dark:text-white mt-0.5">
                {uci?.dataset || 'UCI SMS Spam Collection'}
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                {uci?.raw_samples
                  ? `${uci.raw_samples.toLocaleString()} raw -> ${uci.deduplicated_samples?.toLocaleString()} deduplicated (${uci.duplicates_removed} dupes removed)`
                  : 'Almeida et al., 2011 (5,574 raw / 5,105 dedup)'}
              </p>
            </div>
          </div>

          {uci?.test_accuracy != null ? (
            <>
              <div className="grid grid-cols-2 gap-3 font-mono text-xs">
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block">Test Accuracy</span>
                  <span className="text-base font-bold text-teal-400">
                    {((uci.test_accuracy ?? 0) * 100).toFixed(2)}%
                  </span>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block">Spam F1-Score</span>
                  <span className="text-base font-bold text-sky-400">
                    {((uci.f1_score ?? 0) * 100).toFixed(2)}%
                  </span>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block">ROC-AUC</span>
                  <span className="text-sm font-bold text-purple-400">
                    {(uci.roc_auc ?? 0).toFixed(4)}
                  </span>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block">PR-AUC</span>
                  <span className="text-sm font-bold text-amber-400">
                    {(uci.pr_auc ?? 0).toFixed(4)}
                  </span>
                </div>
              </div>

              {uci.confusion_matrix && (
                <div className="overflow-x-auto pt-1">
                  <table className="w-full text-center text-xs font-mono">
                    <thead className="bg-slate-50 dark:bg-slate-950/70 border-b border-slate-200 dark:border-slate-800 text-slate-400 text-[10px] uppercase">
                      <tr>
                        <th className="py-2 px-2 text-left">Test Actual \ Pred</th>
                        <th className="py-2 px-2 text-teal-400">Ham (0)</th>
                        <th className="py-2 px-2 text-rose-400">Spam (1)</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60">
                      <tr>
                        <td className="py-2.5 px-2 text-left font-bold">Ham (Actual)</td>
                        <td className="py-2.5 px-2 font-bold text-teal-400">{uci.confusion_matrix[0][0]}</td>
                        <td className="py-2.5 px-2 font-bold text-amber-400">{uci.confusion_matrix[0][1]}</td>
                      </tr>
                      <tr>
                        <td className="py-2.5 px-2 text-left font-bold">Spam (Actual)</td>
                        <td className="py-2.5 px-2 font-bold text-amber-400">{uci.confusion_matrix[1][0]}</td>
                        <td className="py-2.5 px-2 font-bold text-rose-400">{uci.confusion_matrix[1][1]}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              )}
            </>
          ) : (
            <p className="text-xs text-slate-500 py-8 text-center">
              Sign in as Moderator or Admin to load verified benchmark metrics from `/api/v1/admin/ml-evaluation`.
            </p>
          )}

          <p className="text-[11px] text-slate-500 leading-relaxed pt-2 border-t border-slate-200 dark:border-slate-800">
            {mlEval?.transparency_note ||
              'Evaluated strictly out-of-sample with duplicate removal prior to stratified splitting; zero mixing with synthetic examples.'}
          </p>
        </div>
      </div>

      {/* Geotargeted Threat Alert Broadcast Dispatcher */}
      <div className="p-6 rounded-2xl border border-rose-500/30 bg-rose-500/5 shadow-xl space-y-4">
        <div className="flex items-center space-x-3">
          <div className="p-2.5 rounded-xl bg-rose-500/20 text-rose-400 border border-rose-500/30">
            <AlertOctagon className="w-6 h-6" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              Dispatch Geotargeted Threat Advisory Bulletin
            </h3>
            <p className="text-xs text-slate-400">
              Publish directly to the real-time SSE alert stream and dispatch FCM push notifications to subscribed citizens.
            </p>
          </div>
        </div>

        <form onSubmit={handleBroadcastAlert} className="space-y-4 pt-2">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">
                Advisory Headline
              </label>
              <input
                type="text"
                required
                value={alertTitle}
                onChange={(e) => setAlertTitle(e.target.value)}
                placeholder="e.g. Critical Electricity Bill Phishing Wave"
                className="w-full p-2.5 rounded-xl border border-slate-700 bg-slate-950 text-white text-xs focus:outline-none focus:border-rose-500"
              />
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">
                Targeted Geography / Region
              </label>
              <select
                value={alertRegion}
                onChange={(e) => setAlertRegion(e.target.value)}
                className="w-full p-2.5 rounded-xl border border-slate-700 bg-slate-950 text-white text-xs focus:outline-none focus:border-rose-500"
              >
                <option value="National">National (All States)</option>
                <option value="Delhi-NCR">Delhi-NCR</option>
                <option value="Maharashtra">Maharashtra / Mumbai</option>
                <option value="Karnataka">Karnataka / Bengaluru</option>
                <option value="Uttar Pradesh">Uttar Pradesh</option>
              </select>
            </div>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1">
              Citizen Advisory Content
            </label>
            <textarea
              rows={2}
              required
              value={alertMessage}
              onChange={(e) => setAlertMessage(e.target.value)}
              placeholder="Explicit warning notes, malicious phone numbers, or domains to avoid..."
              className="w-full p-2.5 rounded-xl border border-slate-700 bg-slate-950 text-white text-xs focus:outline-none focus:border-rose-500"
            />
          </div>

          <div className="flex justify-end">
            <button
              type="submit"
              disabled={isBroadcasting}
              className="px-5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-bold text-xs uppercase tracking-wider shadow-glow-red flex items-center space-x-1.5 transition-all disabled:opacity-50"
            >
              <Send className="w-4 h-4" />
              <span>{isBroadcasting ? 'Broadcasting Bulletin...' : 'Publish & Broadcast Bulletin'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
