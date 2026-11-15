import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ShieldCheck,
  FileText,
  Bell,
  Search,
  ExternalLink,
  PlusCircle,
  Clock,
  CheckCircle,
  AlertTriangle,
} from 'lucide-react';
import { RiskGauge } from '../components/common/RiskGauge';
import { StatCard } from '../components/common/StatCard';
import { useAuth } from '../context/AuthContext';
import { SAMPLE_ALERTS } from '../services/demoData';

export const UserDashboardPage: React.FC = () => {
  const { user } = useAuth();

  const [myReports] = useState([
    {
      id: 'REP-2026-9812',
      title: 'Fake Power Disconnection SMS',
      category: 'electricity_bill',
      status: 'verified',
      date: '2026-11-14',
      loss: '₹0 (Averted)',
      riskScore: 94,
    },
    {
      id: 'REP-2026-4410',
      title: 'WhatsApp Work From Home Telegram Task',
      category: 'job_scam',
      status: 'under_review',
      date: '2026-11-12',
      loss: '₹2,500',
      riskScore: 88,
    },
    {
      id: 'REP-2026-1029',
      title: 'Suspicious Bank KYC SMS with Shortlink',
      category: 'phishing',
      status: 'resolved',
      date: '2026-10-28',
      loss: '₹0',
      riskScore: 91,
    },
  ]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Top Banner / Welcome */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md">
        <div className="flex items-center space-x-4">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-sky-500 to-indigo-600 flex items-center justify-center text-white text-xl font-bold uppercase shadow-glow-blue">
            {user?.full_name?.charAt(0) || 'P'}
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-xl font-extrabold text-slate-900 dark:text-white">
                {user?.full_name || 'Citizen Security Dashboard'}
              </h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-teal-500/10 text-teal-400 border border-teal-500/20">
                Verified Citizen
              </span>
            </div>
            <p className="text-xs text-slate-500 font-mono mt-0.5">
              Reputation Score: {user?.reputation_score || 94} • Email: {user?.email || 'prajwal@example.com'}
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-3">
          <Link
            to="/checker"
            className="px-4 py-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 hover:bg-slate-100 dark:hover:bg-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-200 flex items-center space-x-1.5 transition-colors"
          >
            <Search className="w-4 h-4 text-sky-400" />
            <span>New Scam Check</span>
          </Link>
          <Link
            to="/report"
            className="px-4 py-2 rounded-xl bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold shadow-glow-blue flex items-center space-x-1.5 transition-colors"
          >
            <PlusCircle className="w-4 h-4" />
            <span>Lodge Incident</span>
          </Link>
        </div>
      </div>

      {/* Security Health Score & Metrics (VaultGuard Reference 8 style) */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md flex flex-col items-center justify-center text-center">
          <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400 mb-2">
            Personal Cyber Threat Hygiene
          </span>
          <RiskGauge score={94} verdict="BENIGN" size={170} />
          <p className="text-xs text-slate-500 mt-2">
            No compromised credentials or linked mule accounts detected.
          </p>
        </div>

        <div className="md:col-span-2 grid grid-cols-1 sm:grid-cols-2 gap-4">
          <StatCard
            title="My Reported Incidents"
            value="3"
            subtitle="2 verified by CERT analysts"
            icon={FileText}
            accentColor="teal"
          />
          <StatCard
            title="Active Bulletins in Region"
            value="2"
            subtitle="Electricity Bill & CBI call alert"
            icon={Bell}
            accentColor="amber"
          />
          <StatCard
            title="Community Trust Tier"
            value="Level 4"
            subtitle="Top 5% active reporter"
            icon={ShieldCheck}
            accentColor="blue"
          />
          <StatCard
            title="Fraud Averted Amount"
            value="₹4,820"
            subtitle="Verified zero-loss"
            icon={AlertTriangle}
            accentColor="purple"
          />
        </div>
      </div>

      {/* My Reports Table */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xl overflow-hidden">
        <div className="p-5 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-900 dark:text-white">
              My Lodged Incident Reports
            </h3>
            <p className="text-xs text-slate-500">
              Track real-time moderator review and syndicate correlation progress.
            </p>
          </div>
          <Link
            to="/report"
            className="text-xs font-semibold text-sky-500 hover:underline flex items-center space-x-1"
          >
            <span>File New Report</span>
            <ExternalLink className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 dark:bg-slate-950/70 border-b border-slate-200 dark:border-slate-800 text-slate-400 font-mono text-[11px] uppercase tracking-wider">
              <tr>
                <th className="py-3 px-4">Tracking ID</th>
                <th className="py-3 px-4">Incident Headline</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Reported Date</th>
                <th className="py-3 px-4">Triage Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60 font-mono">
              {myReports.map((rep) => (
                <tr key={rep.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/40">
                  <td className="py-3.5 px-4 font-bold text-sky-400">{rep.id}</td>
                  <td className="py-3.5 px-4 font-semibold text-slate-800 dark:text-slate-200 font-sans">
                    {rep.title}
                  </td>
                  <td className="py-3.5 px-4 capitalize text-slate-500">
                    {rep.category.replace('_', ' ')}
                  </td>
                  <td className="py-3.5 px-4 text-slate-400">{rep.date}</td>
                  <td className="py-3.5 px-4">
                    <span
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-bold border uppercase ${
                        rep.status === 'verified'
                          ? 'bg-teal-500/10 text-teal-400 border-teal-500/20'
                          : rep.status === 'under_review'
                          ? 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                          : 'bg-sky-500/10 text-sky-400 border-sky-500/20'
                      }`}
                    >
                      {rep.status === 'verified' && <CheckCircle className="w-3 h-3 mr-1" />}
                      {rep.status === 'under_review' && <Clock className="w-3 h-3 mr-1" />}
                      {rep.status.replace('_', ' ')}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Geotargeted Community Alerts */}
      <div className="space-y-4">
        <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
          Geotargeted Threat Alerts
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {SAMPLE_ALERTS.map((alt) => (
            <div
              key={alt.id}
              className="p-5 rounded-2xl border border-rose-500/30 bg-rose-500/5 backdrop-blur-sm space-y-2"
            >
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono font-bold uppercase px-2 py-0.5 rounded bg-rose-500/20 text-rose-400 border border-rose-500/30">
                  {alt.alert_level}
                </span>
                <span className="text-xs font-mono text-slate-400">{alt.target_region}</span>
              </div>
              <h4 className="text-sm font-bold text-slate-900 dark:text-white">{alt.title}</h4>
              <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                {alt.message}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
