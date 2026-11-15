import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  Cpu,
  Activity,
  Send,
  CheckCircle,
  AlertOctagon,
  RefreshCw,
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
import { AdminOverview, AdminAnalytics } from '../types';
import { useToast } from '../context/ToastContext';

export const AdminDashboardPage: React.FC = () => {
  const { success, warning, error } = useToast();

  const [alertTitle, setAlertTitle] = useState('');
  const [alertRegion, setAlertRegion] = useState('National');
  const [alertMessage, setAlertMessage] = useState('');
  const [isBroadcasting, setIsBroadcasting] = useState(false);
  const [overview, setOverview] = useState<AdminOverview | null>(null);
  const [analytics, setAnalytics] = useState<AdminAnalytics | null>(null);
  const [isLiveTelemetry, setIsLiveTelemetry] = useState(false);

  useEffect(() => {
    let isMounted = true;
    const loadTelemetry = async () => {
      try {
        const [ovData, anData] = await Promise.allSettled([
          adminService.getOverview(),
          adminService.getAnalytics(),
        ]);
        if (isMounted) {
          if (ovData.status === 'fulfilled') {
            setOverview(ovData.value);
            setIsLiveTelemetry(true);
          }
          if (anData.status === 'fulfilled') {
            setAnalytics(anData.value);
            setIsLiveTelemetry(true);
          }
        }
      } catch (err) {
        console.warn('Admin telemetry defaulting to baseline snapshot', err);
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
        category: 'general',
        target_region: alertRegion,
        message: alertMessage,
      });

      setAlertTitle('');
      setAlertMessage('');
      if (res.fcm_dispatched) {
        success('Threat Bulletin Dispatched', `Alert active & push notifications dispatched to target region (${alertRegion}) via Firebase Cloud Messaging.`);
      } else {
        success('Threat Bulletin Saved', `Alert saved to database. FCM push status: ${res.fcm_error || 'Sandbox mode (unconfigured credentials)'}`);
      }
    } catch (err: any) {
      console.error('Broadcast failure:', err);
      const errMsg = err.response?.data?.detail || err.message || 'Unable to broadcast threat bulletin';
      error('Broadcast Failed', typeof errMsg === 'string' ? errMsg : JSON.stringify(errMsg));
    } finally {
      setIsBroadcasting(false);
    }
  };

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
            Model telemetry, ROC performance curves, confusion matrix, and emergency alert broadcast dispatch.
          </p>
        </div>

        <div className="flex items-center space-x-2 text-xs font-mono">
          <span className="px-3 py-1.5 rounded-lg bg-teal-500/10 text-teal-400 border border-teal-500/20 font-bold">
            MODEL PIPELINE: OPERATIONAL
          </span>
        </div>
      </div>

      {/* High-Level Operational Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total User Network"
          value={overview?.total_users != null ? overview.total_users.toLocaleString() : '8,420'}
          subtitle={isLiveTelemetry ? 'Active database contributors' : '790 active contributors'}
          icon={Activity}
          trend={{ value: "+12%", isUpward: true, isGood: true }}
          accentColor="blue"
        />
        <StatCard
          title="Verified Scams"
          value={overview?.total_verified_scams != null ? overview.total_verified_scams.toLocaleString() : '1,410'}
          subtitle={isLiveTelemetry ? 'Triage verified records' : 'Triage verified'}
          icon={CheckCircle}
          trend={{ value: "+8%", isUpward: true, isGood: false }}
          accentColor="teal"
        />
        <StatCard
          title="Syndicate Clusters"
          value={overview?.active_campaigns != null ? overview.active_campaigns.toString() : '38'}
          subtitle={isLiveTelemetry ? 'Active correlated syndicates' : '4 contained this week'}
          icon={ShieldAlert}
          accentColor="red"
        />
        <StatCard
          title="ML Latency (P99)"
          value="41.2 ms"
          subtitle="FastAPI async worker"
          icon={Cpu}
          accentColor="purple"
        />
      </div>

      {/* Incident Velocity & Loss Chart (NetManageIT Reference 6 style) */}
      <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
              Weekly Threat Surge Velocity & Financial Footprint
            </h3>
            <p className="text-xs text-slate-500">
              Correlated telemetry across all reporting channels.
            </p>
          </div>
          <span className="text-xs font-mono text-rose-400 font-bold">
            Cumulative Loss: ₹88.0 Lakhs
          </span>
        </div>

        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={SAMPLE_ML_METRICS.incident_velocity}>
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
        </div>
      </div>

      {/* Machine Learning Model Performance Section (Inspired by Reference Images 3 & 5) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* ML Summary Card & ROC Curve (7 cols) */}
        <div className="lg:col-span-7 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md space-y-6">
          <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-slate-800">
            <div>
              <span className="text-[10px] font-mono font-bold uppercase text-sky-400">
                Current Model: {analytics?.ml_metrics?.model_name || SAMPLE_ML_METRICS.model_name}
              </span>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">
                Receiver Operating Characteristic (ROC Curve)
              </h3>
            </div>
            <span className="text-xs font-mono font-bold text-teal-400 bg-teal-500/10 px-2.5 py-1 rounded-lg border border-teal-500/20">
              AUC: {analytics?.ml_metrics?.roc_auc || SAMPLE_ML_METRICS.roc_auc}
            </span>
          </div>

          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={SAMPLE_ML_METRICS.roc_curve}>
                <XAxis dataKey="fpr" stroke="#64748b" fontSize={11} label={{ value: 'False Positive Rate', position: 'insideBottom', offset: -5, fill: '#64748b', fontSize: 10 }} />
                <YAxis stroke="#64748b" fontSize={11} label={{ value: 'True Positive Rate', angle: -90, position: 'insideLeft', fill: '#64748b', fontSize: 10 }} />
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
                  dot={{ r: 4, fill: '#14b8a6' }}
                  name="Model Sensitivity"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Model Core Performance KPI Badges */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2 font-mono text-center">
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase block">Accuracy</span>
              <span className="text-sm font-bold text-sky-400">
                {(((analytics?.ml_metrics?.accuracy ?? SAMPLE_ML_METRICS.accuracy)) * 100).toFixed(1)}%
              </span>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase block">F1-Score</span>
              <span className="text-sm font-bold text-teal-400">
                {(((analytics?.ml_metrics?.f1_score ?? SAMPLE_ML_METRICS.f1_score)) * 100).toFixed(1)}%
              </span>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase block">Precision</span>
              <span className="text-sm font-bold text-purple-400">
                {(((analytics?.ml_metrics?.precision ?? SAMPLE_ML_METRICS.precision)) * 100).toFixed(1)}%
              </span>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase block">Recall</span>
              <span className="text-sm font-bold text-amber-400">
                {(((analytics?.ml_metrics?.recall ?? SAMPLE_ML_METRICS.recall)) * 100).toFixed(1)}%
              </span>
            </div>
          </div>
        </div>

        {/* Confusion Matrix Table (5 cols) */}
        <div className="lg:col-span-5 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md space-y-4">
          <div>
            <span className="text-[10px] font-mono font-bold uppercase text-purple-400">
              Multiclass Evaluation
            </span>
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              Model Confusion Matrix
            </h3>
            <p className="text-xs text-slate-500">
              Evaluated on n = 48,620 cross-validated national samples.
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-center text-xs font-mono">
              <thead className="bg-slate-50 dark:bg-slate-950/70 border-b border-slate-200 dark:border-slate-800 text-slate-400 text-[10px] uppercase">
                <tr>
                  <th className="py-2.5 px-2 text-left">Actual \ Pred</th>
                  <th className="py-2.5 px-2 text-teal-400">Benign</th>
                  <th className="py-2.5 px-2 text-sky-400">Phishing</th>
                  <th className="py-2.5 px-2 text-amber-400">UPI</th>
                  <th className="py-2.5 px-2 text-rose-400">Extort</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60">
                {SAMPLE_ML_METRICS.confusion_matrix.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 dark:hover:bg-slate-800/40">
                    <td className="py-3 px-2 text-left font-bold text-slate-300">
                      {row.label.split(' ')[0]}
                    </td>
                    <td className="py-3 px-2 font-bold text-slate-200 bg-teal-500/5">
                      {row.Benign}
                    </td>
                    <td className="py-3 px-2 font-bold text-slate-200 bg-sky-500/5">
                      {row.Phishing}
                    </td>
                    <td className="py-3 px-2 font-bold text-slate-200 bg-amber-500/5">
                      {row.UPI_Fraud}
                    </td>
                    <td className="py-3 px-2 font-bold text-slate-200 bg-rose-500/5">
                      {row.Extortion}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <p className="text-[11px] text-slate-500 leading-relaxed pt-2 border-t border-slate-200 dark:border-slate-800">
            Retrained continuously via Active Learning feedback loops on verified moderator decisions.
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
              Broadcast high-priority push notifications and web alerts to citizens in targeted regions.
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
              <span>{isBroadcasting ? 'Broadcasting Bulletin...' : 'Broadcast National Bulletin'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
