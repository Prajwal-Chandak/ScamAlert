import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import {
  ShieldAlert,
  Search,
  ArrowRight,
  ShieldCheck,
  Cpu,
  Network,
  BellRing,
  Smartphone,
  ExternalLink,
  ChevronRight,
  Lock,
  Zap,
  ClipboardPaste,
  Database,
} from 'lucide-react';
import { StatCard } from '../components/common/StatCard';
import { campaignService, telemetryService } from '../services/api';
import { Campaign } from '../types';
import { useToast } from '../context/ToastContext';

export const LandingPage: React.FC = () => {
  const navigate = useNavigate();
  const { info } = useToast();
  const [quickInput, setQuickInput] = useState('');
  const [liveCampaigns, setLiveCampaigns] = useState<Campaign[]>([]);
  const [telemetry, setTelemetry] = useState<{
    total_reports: number;
    active_campaigns: number;
    reported_financial_loss: number;
    avg_ml_inference_ms: number;
    ml_test_accuracy?: number;
  } | null>(null);

  useEffect(() => {
    let mounted = true;
    Promise.allSettled([
      telemetryService.getPublicTelemetry(),
      campaignService.getCampaigns({ status: 'active' }),
    ]).then(([telRes, campRes]) => {
      if (!mounted) return;
      if (telRes.status === 'fulfilled') setTelemetry(telRes.value);
      if (campRes.status === 'fulfilled') setLiveCampaigns(campRes.value.items || []);
    });
    return () => {
      mounted = false;
    };
  }, []);

  const handlePasteClipboard = async () => {
    try {
      const txt = await navigator.clipboard.readText();
      if (txt) {
        setQuickInput(txt);
        info('Clipboard Pasted', 'Ready to analyze suspicious content.');
      }
    } catch {
      info('Clipboard Access', 'Use Ctrl+V to paste directly into the search bar.');
    }
  };

  const handleQuickCheck = (e: React.FormEvent) => {
    e.preventDefault();
    if (!quickInput.trim()) return;
    navigate(`/checker?query=${encodeURIComponent(quickInput.trim())}`);
  };

  return (
    <div className="space-y-20 pb-20">
      {/* Hero Section */}
      <section className="relative pt-12 md:pt-20 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
        {/* Glow ambient background */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[350px] bg-sky-500/10 dark:bg-sky-500/5 blur-[120px] rounded-full pointer-events-none" />

        <div className="relative text-center max-w-4xl mx-auto space-y-6">
          <div className="inline-flex items-center space-x-2 px-3 py-1.5 rounded-full border border-sky-500/30 bg-sky-500/10 text-sky-400 text-xs font-semibold tracking-wide">
            <span className="w-2 h-2 rounded-full bg-sky-400 animate-ping"></span>
            <span>NATIONAL DIGITAL FRAUD EARLY WARNING SYSTEM</span>
          </div>

          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-[1.15]">
            Neutralizing Digital Scams Through{' '}
            <span className="bg-gradient-to-r from-sky-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">
              Community Intelligence
            </span>
          </h1>

          <p className="text-base sm:text-lg text-slate-600 dark:text-slate-300 max-w-2xl mx-auto leading-relaxed">
            Stop emerging fraud before it spreads. ScamAlert correlates phishing SMS, extortion calls, and predatory loan APKs into actionable syndicate intelligence with explainable AI.
          </p>

          {/* Live Quick Scam Checker Input */}
          <div className="pt-4 max-w-2xl mx-auto">
            <form
              onSubmit={handleQuickCheck}
              className="relative flex items-center p-2 rounded-2xl border-2 border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/90 shadow-2xl focus-within:border-sky-500 transition-all duration-200"
            >
              <div className="pl-3 pr-2 text-slate-400">
                <Search className="w-5 h-5" />
              </div>
              <input
                type="text"
                value={quickInput}
                onChange={(e) => setQuickInput(e.target.value)}
                placeholder="Paste suspicious SMS text, phishing URL, UPI ID or phone number..."
                className="w-full bg-transparent border-none text-slate-900 dark:text-white placeholder-slate-400 text-sm focus:outline-none focus:ring-0 py-2"
              />
              <button
                type="button"
                onClick={handlePasteClipboard}
                title="Paste from Clipboard"
                className="p-2 mr-1.5 rounded-lg text-slate-400 hover:text-sky-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
              >
                <ClipboardPaste className="w-4 h-4" />
              </button>
              <button
                type="submit"
                className="shrink-0 px-5 py-2.5 rounded-xl bg-gradient-to-r from-[#2563EB] to-[#14B8A6] hover:opacity-95 text-white font-semibold text-xs tracking-wide shadow-glow-blue flex items-center space-x-1.5 transition-all"
              >
                <span>Analyze Threat</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>
            <div className="flex items-center justify-center space-x-4 mt-3 text-xs text-slate-500 dark:text-slate-400">
              <span className="flex items-center">
                <Lock className="w-3.5 h-3.5 text-teal-400 mr-1" />
                Zero-Knowledge Privacy
              </span>
              <span>•</span>
              <span className="flex items-center">
                <Zap className="w-3.5 h-3.5 text-amber-400 mr-1" />
                {telemetry ? `${telemetry.avg_ml_inference_ms}ms ML Inference` : 'Real-Time ML Inference'}
              </span>
              <span>•</span>
              <span className="flex items-center">
                <ShieldCheck className="w-3.5 h-3.5 text-sky-400 mr-1" />
                Explainable Risk Score
              </span>
            </div>
          </div>
        </div>

        {/* Live Telemetry Stat Cards Grid (Real Database Metrics) */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-16">
          <StatCard
            title="Live Community Reports"
            value={telemetry ? telemetry.total_reports.toLocaleString() : '—'}
            subtitle="Verified & queued filings"
            icon={ShieldAlert}
            accentColor="blue"
          />
          <StatCard
            title="Active Fraud Campaigns"
            value={telemetry ? telemetry.active_campaigns.toString() : '—'}
            subtitle="Verified active clusters"
            icon={Network}
            accentColor="red"
          />
          <StatCard
            title="Reported Financial Loss"
            value={
              telemetry
                ? `₹${(telemetry.reported_financial_loss / 100000).toFixed(2)}L`
                : '—'
            }
            subtitle="Aggregate documented impact"
            icon={ShieldCheck}
            accentColor="teal"
          />
          <StatCard
            title="Classifier Latency"
            value={telemetry ? `${telemetry.avg_ml_inference_ms} ms` : '—'}
            subtitle={
              telemetry?.ml_test_accuracy
                ? `Held-out Acc: ${(telemetry.ml_test_accuracy * 100).toFixed(1)}%`
                : 'FastAPI + Scikit-Learn'
            }
            icon={Cpu}
            accentColor="purple"
          />
        </div>
      </section>

      {/* How It Works Architecture Pipeline */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <h2 className="text-xs font-bold font-mono uppercase tracking-widest text-sky-500">
            Intelligent Defense Architecture
          </h2>
          <p className="text-2xl sm:text-3xl font-bold tracking-tight text-slate-900 dark:text-white mt-2">
            From Suspicious Signal to Syndicate Neutralization
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          {[
            {
              step: '01',
              title: 'Multimodal Ingestion',
              desc: 'Submissions accepted via raw text, phishing URLs, UPI VPAs, phone numbers, and OCR screenshot uploads with automatic PII masking.',
              icon: Search,
              color: 'text-sky-400',
            },
            {
              step: '02',
              title: 'Vector & Risk Scoring',
              desc: 'High-dimensional embeddings generated with pgvector (384-dim) combined with heuristic signals for explainable risk verdict.',
              icon: Cpu,
              color: 'text-teal-400',
            },
            {
              step: '03',
              title: 'Campaign Correlation',
              desc: 'Cytoscape graph clustering links isolated reports to root cybercrime syndicates based on shared infrastructure and mule accounts.',
              icon: Network,
              color: 'text-purple-400',
            },
            {
              step: '04',
              title: 'Early Warning Broadcast',
              desc: 'Immediate geotargeted community bulletins warn vulnerable citizens and forward verified indicators to the 1930 / I4C framework.',
              icon: BellRing,
              color: 'text-rose-400',
            },
          ].map((item, idx) => (
            <div
              key={idx}
              className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 backdrop-blur-sm relative group hover:border-slate-700 transition-colors"
            >
              <div className="text-3xl font-extrabold font-mono text-slate-200 dark:text-slate-800 mb-4 group-hover:text-sky-500/30 transition-colors">
                {item.step}
              </div>
              <div className={`p-3 rounded-xl bg-slate-100 dark:bg-slate-800 w-fit mb-4 ${item.color}`}>
                <item.icon className="w-5 h-5" />
              </div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white mb-2">
                {item.title}
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                {item.desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Verified Campaign Highlights Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col sm:flex-row items-start sm:items-end justify-between mb-8 gap-4">
          <div>
            <h2 className="text-xs font-bold font-mono uppercase tracking-widest text-rose-500">
              Active Threat Intelligence
            </h2>
            <p className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white mt-1">
              High-Risk Coordinated Fraud Syndicates
            </p>
          </div>
          <Link
            to="/campaigns"
            className="inline-flex items-center text-xs font-semibold text-sky-500 hover:text-sky-400"
          >
            <span>Explore Full Campaign Graph</span>
            <ChevronRight className="w-4 h-4 ml-1" />
          </Link>
        </div>

        {liveCampaigns.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {liveCampaigns.slice(0, 3).map((camp) => (
              <div
                key={camp.id}
                className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/80 shadow-md flex flex-col justify-between"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20 font-mono">
                      {camp.severity} SEVERITY
                    </span>
                    <span className="text-xs font-mono text-slate-400">
                      {camp.total_reports_count} reports
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-slate-900 dark:text-white line-clamp-1">
                    {camp.title}
                  </h3>
                  <p className="text-xs text-slate-500 dark:text-slate-400 line-clamp-3 leading-relaxed">
                    {camp.description}
                  </p>

                  {/* Threat Indicators preview */}
                  <div className="pt-2">
                    <p className="text-[10px] font-mono uppercase font-semibold text-slate-400 mb-1.5">
                      Extracted IOCs
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {(camp.indicators_summary || []).map((ioc, i) => (
                        <span
                          key={i}
                          className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700"
                        >
                          {ioc.type}: {ioc.value}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between text-xs">
                  <div>
                    <span className="text-slate-400 text-[11px] block">Impact Reported</span>
                    <span className="font-bold font-mono text-rose-500 dark:text-rose-400">
                      ₹{(camp.total_financial_loss / 100000).toFixed(2)} Lakhs
                    </span>
                  </div>
                  <Link
                    to="/campaigns"
                    className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-sky-600 hover:text-white text-slate-700 dark:text-slate-200 font-medium transition-colors"
                  >
                    Analyze Node
                  </Link>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="p-8 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/50 text-center space-y-3">
            <Database className="w-8 h-8 text-[#14B8A6] mx-auto" />
            <h3 className="text-sm font-bold text-slate-900 dark:text-white">
              Clean Production Database — No Verified Campaigns Active Yet
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 max-w-lg mx-auto">
              Verified campaigns appear here once community reports are correlated and approved by an authorized moderator. Visit the Campaign Graph to inspect Competition Demo Mode topologies.
            </p>
            <div className="pt-1 flex justify-center gap-3">
              <Link
                to="/campaigns"
                className="px-4 py-2 rounded-xl bg-[#2563EB] hover:bg-blue-500 text-white text-xs font-semibold transition-colors"
              >
                Open Campaign Explorer
              </Link>
              <Link
                to="/report"
                className="px-4 py-2 rounded-xl border border-slate-300 dark:border-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:border-[#14B8A6]"
              >
                Submit Incident Report
              </Link>
            </div>
          </div>
        )}
      </section>

      {/* Mobile App Promotion Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="relative rounded-3xl border border-slate-200 dark:border-slate-800 bg-gradient-to-r from-slate-900 via-slate-950 to-indigo-950 p-8 sm:p-12 overflow-hidden text-white shadow-2xl">
          <div className="relative z-10 max-w-2xl space-y-4">
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-teal-500/10 border border-teal-500/30 text-teal-400 text-xs font-semibold">
              <Smartphone className="w-3.5 h-3.5" />
              <span>CROSS-PLATFORM DEFENSE FOR ANDROID</span>
            </div>
            <h2 className="text-3xl font-extrabold tracking-tight">
              Real-Time Scam Defense on Your Smartphone
            </h2>
            <p className="text-sm text-slate-300 leading-relaxed">
              Install the ScamAlert mobile companion built in Flutter. Enjoy instant SMS scanner, call identifier warnings, and instant community broadcasts right to your notifications.
            </p>
            <div className="pt-2 flex flex-wrap gap-4 items-center">
              <a
                href="#download-apk"
                className="px-5 py-2.5 rounded-xl bg-sky-600 hover:bg-sky-500 text-white font-semibold text-xs shadow-glow-blue flex items-center space-x-2 transition-all"
              >
                <Smartphone className="w-4 h-4" />
                <span>Download Android Client</span>
              </a>
              <Link
                to="/checker"
                className="px-5 py-2.5 rounded-xl border border-slate-700 bg-slate-800/80 hover:bg-slate-700 text-slate-200 font-semibold text-xs flex items-center space-x-2 transition-colors"
              >
                <span>Launch Web Scanner</span>
                <ExternalLink className="w-4 h-4" />
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};
