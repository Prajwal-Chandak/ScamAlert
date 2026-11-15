import React, { useState } from 'react';
import {
  Search,
  Filter,
  Globe,
  Phone,
  CreditCard,
  Smartphone,
  Copy,
  ShieldAlert,
  Check,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import { SAMPLE_INDICATORS, SAMPLE_ML_METRICS } from '../services/demoData';
import { useToast } from '../context/ToastContext';

export const ThreatExplorerPage: React.FC = () => {
  const { success } = useToast();
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('all');
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const filteredIndicators = SAMPLE_INDICATORS.filter((ind) => {
    const matchesSearch =
      ind.masked_value.toLowerCase().includes(searchTerm.toLowerCase()) ||
      ind.indicator_type.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesType = filterType === 'all' || ind.indicator_type === filterType;
    return matchesSearch && matchesType;
  });

  const copyToClipboard = (id: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    success('Copied to Clipboard', text);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const getIndicatorIcon = (type: string) => {
    switch (type) {
      case 'domain':
      case 'url':
        return <Globe className="w-4 h-4 text-sky-400" />;
      case 'phone':
        return <Phone className="w-4 h-4 text-amber-400" />;
      case 'upi_id':
        return <CreditCard className="w-4 h-4 text-teal-400" />;
      case 'apk_hash':
        return <Smartphone className="w-4 h-4 text-purple-400" />;
      default:
        return <ShieldAlert className="w-4 h-4 text-slate-400" />;
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Page Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-mono font-bold uppercase tracking-widest text-sky-500">
            National IOC Repository
          </span>
          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white mt-1">
            Threat Intelligence Explorer
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Real-time feed of scrubbed indicators of compromise (IOCs) correlated from verified citizen reports.
          </p>
        </div>

        <div className="flex items-center space-x-2 text-xs font-mono">
          <span className="px-3 py-1.5 rounded-lg bg-teal-500/10 text-teal-400 border border-teal-500/20 font-bold">
            FEED: LIVE STREAM
          </span>
          <span className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 text-slate-400 border border-slate-200 dark:border-slate-700">
            3,412 ACTIVE IOCs
          </span>
        </div>
      </div>

      {/* Category Chart & Distribution Widget */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md">
          <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400 mb-4">
            Threat Volume Distribution by Modus Operandi
          </h3>
          <div className="h-48 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={SAMPLE_ML_METRICS.category_distribution} layout="vertical">
                <XAxis type="number" stroke="#64748b" fontSize={11} />
                <YAxis dataKey="name" type="category" stroke="#94a3b8" fontSize={11} width={130} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#1e293b',
                    borderRadius: '8px',
                    color: '#fff',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="count" radius={[0, 6, 6, 0]}>
                  {SAMPLE_ML_METRICS.category_distribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-md flex flex-col justify-between">
          <div className="space-y-4">
            <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
              Sinkhole & Takedown Status
            </h3>
            <div className="space-y-3 text-xs">
              <div className="flex items-center justify-between p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                <span className="text-slate-500">Domains Blocked</span>
                <span className="font-mono font-bold text-sky-400">1,248</span>
              </div>
              <div className="flex items-center justify-between p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                <span className="text-slate-500">UPI VPAs Frozen</span>
                <span className="font-mono font-bold text-teal-400">894</span>
              </div>
              <div className="flex items-center justify-between p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                <span className="text-slate-500">Mule Numbers Flagged</span>
                <span className="font-mono font-bold text-amber-400">1,620</span>
              </div>
            </div>
          </div>
          <p className="text-[11px] text-slate-400 pt-4 border-t border-slate-200 dark:border-slate-800 leading-relaxed">
            Data automatically synced with Telecom Cyber Fraud Takedown and Indian Cyber Crime Coordination Centre (I4C).
          </p>
        </div>
      </div>

      {/* Search and Filters */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search indicator or pattern..."
            className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs focus:outline-none focus:border-sky-500 text-slate-900 dark:text-white"
          />
        </div>

        <div className="flex items-center space-x-2 overflow-x-auto w-full sm:w-auto pb-1 sm:pb-0">
          <Filter className="w-4 h-4 text-slate-400 shrink-0" />
          {[
            { id: 'all', label: 'All' },
            { id: 'domain', label: 'Domains' },
            { id: 'phone', label: 'Phone' },
            { id: 'upi_id', label: 'UPI' },
            { id: 'apk_hash', label: 'APKs' },
          ].map((f) => (
            <button
              key={f.id}
              onClick={() => setFilterType(f.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-colors ${
                filterType === f.id
                  ? 'bg-sky-500 text-white'
                  : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 hover:text-white'
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      </div>

      {/* Indicators Table */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 dark:bg-slate-950/70 border-b border-slate-200 dark:border-slate-800 text-slate-400 font-mono text-[11px] uppercase tracking-wider">
              <tr>
                <th className="py-3.5 px-4">Entity Type</th>
                <th className="py-3.5 px-4">Masked Value</th>
                <th className="py-3.5 px-4">Threat Risk</th>
                <th className="py-3.5 px-4">Occurrences</th>
                <th className="py-3.5 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60 font-mono">
              {filteredIndicators.map((ind) => (
                <tr
                  key={ind.id}
                  className="hover:bg-slate-50 dark:hover:bg-slate-800/40 transition-colors"
                >
                  <td className="py-4 px-4">
                    <div className="flex items-center space-x-2">
                      <div className="p-1.5 rounded-md bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700">
                        {getIndicatorIcon(ind.indicator_type)}
                      </div>
                      <span className="font-semibold capitalize text-slate-800 dark:text-slate-200">
                        {ind.indicator_type.replace('_', ' ')}
                      </span>
                    </div>
                  </td>
                  <td className="py-4 px-4 font-semibold text-slate-900 dark:text-slate-100">
                    {ind.masked_value}
                  </td>
                  <td className="py-4 px-4">
                    <span
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${
                        ind.threat_score >= 95
                          ? 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                          : ind.threat_score >= 90
                          ? 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                          : 'bg-sky-500/10 text-sky-400 border-sky-500/30'
                      }`}
                    >
                      {ind.threat_score} / 100 CRITICAL
                    </span>
                  </td>
                  <td className="py-4 px-4 text-slate-600 dark:text-slate-400">
                    {ind.occurrences_count} incidents
                  </td>
                  <td className="py-4 px-4 text-right">
                    <button
                      onClick={() => copyToClipboard(ind.id, ind.masked_value)}
                      className="p-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-slate-400 hover:text-white hover:bg-slate-800 transition-colors inline-flex items-center"
                      title="Copy Masked Indicator"
                    >
                      {copiedId === ind.id ? (
                        <Check className="w-3.5 h-3.5 text-teal-400" />
                      ) : (
                        <Copy className="w-3.5 h-3.5" />
                      )}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
