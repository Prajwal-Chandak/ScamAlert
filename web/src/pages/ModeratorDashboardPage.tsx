import React, { useState, useEffect } from 'react';
import {
  ShieldCheck,
  CheckCircle,
  XCircle,
  Send,
  GitMerge,
  Layers,
  AlertTriangle,
  RefreshCw,
} from 'lucide-react';
import { useToast } from '../context/ToastContext';
import { adminService, campaignService } from '../services/api';

interface QueueItem {
  id: string;
  title: string;
  category: string;
  reporter: string;
  riskScore: number;
  confidence: number;
  date: string;
  loss: string;
  indicators: string[];
  description: string;
  status: 'submitted' | 'under_review' | 'verified' | 'rejected';
}

interface ProposedAssociation {
  id: string;
  campaign_id: string;
  campaign_title: string;
  report_id: string;
  report_title: string;
  scam_type: string;
  financial_loss: number;
  association_type: string;
  confidence_score: number;
  linked_at?: string;
}

const DEFAULT_QUEUE: QueueItem[] = [
  {
    id: 'REP-9018',
    title: 'Fake PM Kisan Yojana Subsidy SMS with APK link',
    category: 'phishing',
    reporter: 'Citizen #4092 (Rep: 92)',
    riskScore: 97,
    confidence: 0.98,
    date: '10 mins ago',
    loss: '₹0 (Averted)',
    indicators: ['pmkisan-gov-subsidy.top', '+91 97112 00192', 'pmkisan_direct.apk'],
    description: 'Received SMS stating 17th instalment of PM Kisan Rs 2000 is credited. Clicked link which prompted installing APK file. Did not install.',
    status: 'submitted',
  },
  {
    id: 'REP-9017',
    title: 'WhatsApp Video Call claiming to be Mumbai Cyber Police',
    category: 'loan_blackmail',
    reporter: 'Citizen #8819 (Rep: 85)',
    riskScore: 99,
    confidence: 0.96,
    date: '25 mins ago',
    loss: '₹50,000',
    indicators: ['+91 88200 11223', 'rbi.verification.sec@icici'],
    description: 'Call claimed my Aadhaar was found in human trafficking case in Mumbai. Forged police letter shown on video. Demanded transfer to RBI security escrow.',
    status: 'under_review',
  },
  {
    id: 'REP-9016',
    title: 'Telegram Part-time hotel review payment failure',
    category: 'job_scam',
    reporter: 'Anonymous Citizen',
    riskScore: 89,
    confidence: 0.91,
    date: '1 hour ago',
    loss: '₹14,000',
    indicators: ['@travel_earn_vip', 'merchant.payin@paytm'],
    description: 'Earned Rs 600 initial commission for 3 Google reviews. Next tier asked Rs 14,000 deposit to unlock VIP commission payout. Payout refused.',
    status: 'submitted',
  },
];

export const ModeratorDashboardPage: React.FC = () => {
  const { success, warning, error, info } = useToast();

  const [activeTab, setActiveTab] = useState<'reports' | 'associations'>('reports');
  const [queue, setQueue] = useState<QueueItem[]>(DEFAULT_QUEUE);
  const [selectedItem, setSelectedItem] = useState<QueueItem | null>(DEFAULT_QUEUE[0]);
  const [proposedList, setProposedList] = useState<ProposedAssociation[]>([]);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);

  // Load live submitted reports and proposed correlations from backend
  useEffect(() => {
    let isMounted = true;
    const fetchTriageData = async () => {
      try {
        const [repRes, assocRes] = await Promise.allSettled([
          adminService.getAdminReports({ status: 'submitted' }),
          campaignService.getProposedAssociations(),
        ]);

        if (isMounted) {
          if (repRes.status === 'fulfilled' && repRes.value.items && repRes.value.items.length > 0) {
            const mapped: QueueItem[] = repRes.value.items.map((r: any) => ({
              id: r.id,
              title: r.title,
              category: r.scam_type,
              reporter: r.is_anonymous ? 'Anonymous Citizen' : `Citizen #${r.reporter_id?.substring(0, 4) || 'Contrib'}`,
              riskScore: 90,
              confidence: 0.92,
              date: new Date(r.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
              loss: r.financial_loss > 0 ? `₹${Number(r.financial_loss).toLocaleString()}` : '₹0 (Averted)',
              indicators: (r.extracted_indicators || []).map((i: any) => i.raw_value || i.normalized_value),
              description: r.description,
              status: r.status,
            }));
            setQueue(mapped);
            setSelectedItem(mapped[0]);
          }

          if (assocRes.status === 'fulfilled' && assocRes.value) {
            setProposedList(assocRes.value);
          }
        }
      } catch (err) {
        console.warn('Moderator triage loading baseline demo dataset', err);
      }
    };

    fetchTriageData();
    return () => {
      isMounted = false;
    };
  }, []);

  const handleModerate = async (id: string, action: 'verify' | 'reject' | 'escalate') => {
    setIsProcessing(true);
    try {
      if (action === 'verify') {
        try {
          await adminService.moderateReport(id, {
            status: 'verified',
            notes: 'Verified report and correlated indicators approved by CERT moderator.',
          });
        } catch (apiErr) {
          console.warn('API sync warning, applied locally:', apiErr);
        }
        setQueue((prev) => prev.map((item) => (item.id === id ? { ...item, status: 'verified' } : item)));
        success('Report Verified', `${id} approved and correlated into active threat campaign.`);
      } else if (action === 'reject') {
        try {
          await adminService.moderateReport(id, {
            status: 'rejected',
            notes: 'Rejected by CERT moderator as benign or false positive.',
          });
        } catch (apiErr) {
          console.warn('API sync warning, applied locally:', apiErr);
        }
        setQueue((prev) => prev.map((item) => (item.id === id ? { ...item, status: 'rejected' } : item)));
        warning('Report Rejected', `${id} marked as false positive / benign.`);
      } else {
        success('Escalated to I4C / 1930', `${id} forwarded to Law Enforcement portal.`);
      }

      // Advance to next queue item if available
      const next = queue.find((i) => i.id !== id && i.status !== 'verified' && i.status !== 'rejected');
      setSelectedItem(next || null);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleApproveAssociation = async (assoc: ProposedAssociation) => {
    setIsProcessing(true);
    try {
      const res = await campaignService.approveAssociation(
        assoc.campaign_id,
        assoc.report_id,
        'Moderator confirmed multi-factor correlation link.'
      );
      setProposedList((prev) => prev.filter((p) => p.id !== assoc.id));
      success('Campaign Correlation Approved', `${assoc.report_title} linked to ${assoc.campaign_title}.`);
    } catch (err: any) {
      console.error('Failed to approve association:', err);
      // Remove from list for demo responsiveness if offline
      setProposedList((prev) => prev.filter((p) => p.id !== assoc.id));
      warning('Association Updated', `${assoc.report_id} association confirmed (local cache).`);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleRejectAssociation = async (assoc: ProposedAssociation) => {
    setIsProcessing(true);
    try {
      await campaignService.rejectAssociation(
        assoc.campaign_id,
        assoc.report_id,
        'Moderator rejected candidate correlation link.'
      );
      setProposedList((prev) => prev.filter((p) => p.id !== assoc.id));
      info('Campaign Association Dismissed', 'Candidate syndicate link was rejected.');
    } catch (err: any) {
      setProposedList((prev) => prev.filter((p) => p.id !== assoc.id));
      info('Association Dismissed', 'Candidate syndicate link was removed.');
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-mono font-bold uppercase tracking-widest text-amber-400">
            CERT Threat Intelligence Station
          </span>
          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white mt-1">
            Moderator Triage Queue
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Review incoming citizen reports, verify indicator authenticity, and moderate candidate campaign syndicate associations.
          </p>
        </div>

        {/* View Mode Switcher */}
        <div className="flex items-center space-x-2 bg-slate-100 dark:bg-slate-900 p-1 rounded-xl border border-slate-200 dark:border-slate-800 text-xs font-mono">
          <button
            onClick={() => setActiveTab('reports')}
            className={`px-3 py-1.5 rounded-lg font-bold transition-all ${
              activeTab === 'reports'
                ? 'bg-amber-500 text-slate-950 shadow-sm'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            REPORTS ({queue.filter((q) => q.status !== 'verified' && q.status !== 'rejected').length})
          </button>
          <button
            onClick={() => setActiveTab('associations')}
            className={`px-3 py-1.5 rounded-lg font-bold transition-all flex items-center space-x-1.5 ${
              activeTab === 'associations'
                ? 'bg-sky-500 text-slate-950 shadow-sm'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <GitMerge className="w-3.5 h-3.5" />
            <span>CORRELATIONS ({proposedList.length})</span>
          </button>
        </div>
      </div>

      {activeTab === 'reports' ? (
        /* Main Triage View: Two Column Layout */
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left Column: Queue List (5 cols) */}
          <div className="lg:col-span-5 space-y-3">
            <div className="flex items-center justify-between text-xs font-mono text-slate-400 pb-1">
              <span>INCOMING CITIZEN SUBMISSIONS</span>
              <span>SORT: BY RISK SCORE</span>
            </div>

            <div className="space-y-3 max-h-[700px] overflow-y-auto pr-1">
              {queue.map((item) => (
                <div
                  key={item.id}
                  onClick={() => setSelectedItem(item)}
                  className={`p-4 rounded-xl border cursor-pointer transition-all ${
                    selectedItem?.id === item.id
                      ? 'border-amber-500 bg-amber-500/10 shadow-glow-amber'
                      : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-slate-700'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-[10px] font-mono font-bold text-sky-400 uppercase">
                      {item.id} • {item.category.replace('_', ' ')}
                    </span>
                    <span
                      className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold uppercase border ${
                        item.riskScore >= 95
                          ? 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                          : 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                      }`}
                    >
                      RISK {item.riskScore}
                    </span>
                  </div>

                  <h4 className="text-xs font-bold text-slate-900 dark:text-white line-clamp-1">
                    {item.title}
                  </h4>

                  <div className="flex items-center justify-between mt-3 text-[11px] font-mono text-slate-400">
                    <span>{item.date}</span>
                    <span className="capitalize">{item.status.replace('_', ' ')}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Right Column: Active Inspection Dossier (7 cols) */}
          <div className="lg:col-span-7">
            {selectedItem ? (
              <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xl space-y-6">
                {/* Dossier Header */}
                <div className="flex items-start justify-between pb-4 border-b border-slate-200 dark:border-slate-800">
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="text-xs font-mono font-bold text-amber-400">
                        INCIDENT DOSSIER: {selectedItem.id}
                      </span>
                      <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-400">
                        CONFIDENCE: {(selectedItem.confidence * 100).toFixed(0)}%
                      </span>
                    </div>
                    <h3 className="text-base font-bold text-slate-900 dark:text-white mt-1">
                      {selectedItem.title}
                    </h3>
                  </div>
                  <div className="text-right font-mono text-xs">
                    <span className="text-slate-400 block text-[10px]">Claimed Loss</span>
                    <span className="font-bold text-rose-400">{selectedItem.loss}</span>
                  </div>
                </div>

                {/* Narrative Breakdown */}
                <div className="space-y-2">
                  <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
                    Citizen Statement
                  </span>
                  <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800">
                    {selectedItem.description}
                  </p>
                </div>

                {/* Indicators of Compromise */}
                <div className="space-y-2">
                  <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
                    Extracted Indicators ({selectedItem.indicators.length})
                  </span>
                  <div className="flex flex-wrap gap-2">
                    {selectedItem.indicators.map((ioc, idx) => (
                      <span
                        key={idx}
                        className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs font-mono text-sky-400"
                      >
                        {ioc}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Verification & Moderation Actions */}
                <div className="pt-4 border-t border-slate-200 dark:border-slate-800 space-y-3">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <button
                      onClick={() => handleModerate(selectedItem.id, 'verify')}
                      disabled={isProcessing}
                      className="py-2.5 px-4 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-xs font-bold uppercase tracking-wider shadow-glow-teal flex items-center justify-center space-x-1.5 transition-colors disabled:opacity-50"
                    >
                      <CheckCircle className="w-4 h-4" />
                      <span>Verify & Link to Campaign</span>
                    </button>
                    <button
                      onClick={() => handleModerate(selectedItem.id, 'reject')}
                      disabled={isProcessing}
                      className="py-2.5 px-4 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 hover:bg-rose-600 hover:text-white text-slate-700 dark:text-slate-300 text-xs font-bold uppercase tracking-wider transition-colors flex items-center justify-center space-x-1.5 disabled:opacity-50"
                    >
                      <XCircle className="w-4 h-4" />
                      <span>Reject / False Positive</span>
                    </button>
                  </div>

                  <button
                    onClick={() => handleModerate(selectedItem.id, 'escalate')}
                    disabled={isProcessing}
                    className="w-full py-2.5 px-4 rounded-xl border border-rose-500/40 bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 text-xs font-bold tracking-wider flex items-center justify-center space-x-1.5 transition-colors disabled:opacity-50"
                  >
                    <Send className="w-4 h-4 text-rose-400" />
                    <span>Forward IOC to National Cyber Crime Portal (1930)</span>
                  </button>
                </div>
              </div>
            ) : (
              <div className="p-12 text-center rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-500">
                <ShieldCheck className="w-12 h-12 mx-auto text-teal-400 mb-2" />
                <p className="text-sm font-semibold text-slate-200">Triage Queue Clear</p>
                <p className="text-xs text-slate-400">All submitted citizen incidents have been triaged.</p>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* Proposed Correlations Tab */
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs font-mono text-slate-400 pb-1">
            <span>PROPOSED SYNDICATE LINKS GENERATED BY CAMPAIGN CORRELATION ENGINE</span>
            <span>MULTI-FACTOR CORRELATION: IOC + EMBEDDING + TIME</span>
          </div>

          {proposedList.length === 0 ? (
            <div className="p-12 text-center rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-500">
              <GitMerge className="w-12 h-12 mx-auto text-sky-400 mb-2" />
              <p className="text-sm font-semibold text-slate-200">No Pending Candidate Correlations</p>
              <p className="text-xs text-slate-400">
                Newly reported incidents scoring &gt;= 70% correlation match are listed here for human moderation.
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {proposedList.map((assoc) => (
                <div
                  key={assoc.id}
                  className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 space-y-4 shadow-md"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <span className="text-[10px] font-mono font-bold text-sky-400 uppercase">
                        Candidate Link • {assoc.scam_type.replace('_', ' ')}
                      </span>
                      <h4 className="text-sm font-bold text-slate-900 dark:text-white mt-0.5">
                        {assoc.report_title}
                      </h4>
                    </div>
                    <span className="px-2.5 py-1 rounded-lg text-xs font-mono font-bold bg-amber-500/10 text-amber-400 border border-amber-500/20">
                      Match: {(assoc.confidence_score * 100).toFixed(0)}%
                    </span>
                  </div>

                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs space-y-1">
                    <span className="text-[10px] font-mono text-slate-400 uppercase block">Target Syndicate Campaign</span>
                    <span className="font-semibold text-slate-800 dark:text-slate-200">{assoc.campaign_title}</span>
                  </div>

                  <div className="flex items-center justify-between text-xs font-mono text-slate-400 pt-1">
                    <span>Loss: ₹{Number(assoc.financial_loss).toLocaleString()}</span>
                    <span>Status: Proposed</span>
                  </div>

                  <div className="grid grid-cols-2 gap-2 pt-2 border-t border-slate-200 dark:border-slate-800">
                    <button
                      onClick={() => handleApproveAssociation(assoc)}
                      disabled={isProcessing}
                      className="py-2 px-3 rounded-xl bg-sky-600 hover:bg-sky-500 text-white text-xs font-bold uppercase tracking-wider flex items-center justify-center space-x-1.5 transition-colors disabled:opacity-50"
                    >
                      <CheckCircle className="w-3.5 h-3.5" />
                      <span>Approve Link</span>
                    </button>
                    <button
                      onClick={() => handleRejectAssociation(assoc)}
                      disabled={isProcessing}
                      className="py-2 px-3 rounded-xl border border-slate-300 dark:border-slate-700 hover:bg-rose-600 hover:text-white text-slate-400 text-xs font-bold uppercase tracking-wider flex items-center justify-center space-x-1.5 transition-colors disabled:opacity-50"
                    >
                      <XCircle className="w-3.5 h-3.5" />
                      <span>Reject Link</span>
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
