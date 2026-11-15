import React, { useState, useEffect } from 'react';
import { Download, Layers, ShieldAlert, RefreshCw, Radio, Sparkles, Database } from 'lucide-react';
import { CytoscapeGraph } from '../components/campaigns/CytoscapeGraph';
import { SAMPLE_CAMPAIGNS } from '../services/demoData';
import { campaignService } from '../services/api';
import { Campaign } from '../types';
import { useToast } from '../context/ToastContext';

export const CampaignExplorerPage: React.FC = () => {
  const { success, info } = useToast();
  const [isDemoMode, setIsDemoMode] = useState<boolean>(false);
  const [liveCampaigns, setLiveCampaigns] = useState<Campaign[]>([]);
  const [selectedCampaignId, setSelectedCampaignId] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isLiveConnected, setIsLiveConnected] = useState<boolean>(false);

  const fetchLiveCampaigns = async () => {
    setIsLoading(true);
    try {
      const res = await campaignService.getCampaigns();
      if (res && res.items && res.items.length > 0) {
        setLiveCampaigns(res.items);
        if (!selectedCampaignId || !res.items.some((c) => c.id === selectedCampaignId)) {
          setSelectedCampaignId(res.items[0].id);
        }
        setIsLiveConnected(true);
      } else {
        setLiveCampaigns([]);
        setIsLiveConnected(false);
      }
    } catch (err) {
      console.warn('Could not connect to live campaigns API', err);
      setLiveCampaigns([]);
      setIsLiveConnected(false);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchLiveCampaigns();
  }, []);

  const activeCampaignsList = isDemoMode ? SAMPLE_CAMPAIGNS : liveCampaigns;
  const activeCampaign: Campaign | undefined =
    activeCampaignsList.find((c) => c.id === selectedCampaignId) || activeCampaignsList[0];

  const handleToggleDemoMode = () => {
    const nextMode = !isDemoMode;
    setIsDemoMode(nextMode);
    if (nextMode) {
      setSelectedCampaignId(SAMPLE_CAMPAIGNS[0].id);
      info('Competition Demo Mode Enabled', 'Displaying curated multi-tier fraud syndicate graph for jury evaluation.');
    } else {
      if (liveCampaigns.length > 0) {
        setSelectedCampaignId(liveCampaigns[0].id);
      }
      info('Live Production Feed Enabled', 'Displaying genuine campaigns correlated from the database.');
    }
  };

  const handleStixExport = () => {
    if (!activeCampaign) return;

    const stixBundle = {
      type: 'bundle',
      id: `bundle--${typeof crypto !== 'undefined' && crypto.randomUUID ? crypto.randomUUID() : 'bndl-' + Date.now()}`,
      spec_version: '2.1',
      objects: [
        {
          type: 'threat-actor',
          spec_version: '2.1',
          id: `threat-actor--${activeCampaign.id}`,
          created: activeCampaign.first_detected_at,
          modified: activeCampaign.last_active_at,
          name: activeCampaign.title,
          description: activeCampaign.description,
          threat_actor_types: ['syndicate', 'financial-fraud'],
          aliases: [activeCampaign.title],
          confidence: 92,
        },
        ...(activeCampaign.indicators_summary || []).map((ioc: any, idx: number) => ({
          type: 'indicator',
          spec_version: '2.1',
          id: `indicator--${activeCampaign.id}-${idx}`,
          created: activeCampaign.first_detected_at,
          modified: activeCampaign.last_active_at,
          name: `${ioc.type || 'ioc'}: ${ioc.value || ioc}`,
          pattern_type: 'stix',
          pattern: `[${ioc.type === 'domain' ? 'domain-name:value' : ioc.type === 'phone' ? 'telephone:value' : 'network-traffic:dst_ref'} = '${ioc.value || ioc}']`,
          valid_from: activeCampaign.first_detected_at,
        })),
      ],
    };

    const blob = new Blob([JSON.stringify(stixBundle, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `STIX2.1-${activeCampaign.id}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    success('STIX 2.1 Exported', `Campaign ${activeCampaign.id} intelligence dossier generated in OASIS STIX 2.1 format.`);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Page Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-mono font-bold uppercase tracking-widest text-sky-500">
            Syndicate Correlation Engine
          </span>
          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white mt-1">
            Campaign Threat Graph
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Interactive visual graph of connected fraud infrastructure, mule bank accounts, and victim clusters powered by Cytoscape.js.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {/* Explicit Demo Mode Toggle */}
          <button
            onClick={handleToggleDemoMode}
            className={`px-3 py-1.5 rounded-xl border text-xs font-mono font-bold flex items-center space-x-2 transition-all ${
              isDemoMode
                ? 'border-amber-500/60 bg-amber-500/10 text-amber-400 shadow-glow-amber'
                : 'border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:border-slate-500'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5 text-amber-400" />
            <span>{isDemoMode ? 'DEMO MODE: ON' : 'DEMO MODE: OFF'}</span>
          </button>

          <div className="flex items-center space-x-2 px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs font-mono">
            <Radio className={`w-3.5 h-3.5 ${isLiveConnected && !isDemoMode ? 'text-teal-400 animate-pulse' : 'text-slate-400'}`} />
            <span className={isLiveConnected && !isDemoMode ? 'text-teal-400 font-bold' : 'text-slate-400'}>
              {isDemoMode ? 'SAMPLE DATASET' : isLiveConnected ? 'LIVE CAMPAIGN FEED' : 'STANDBY'}
            </span>
          </div>

          <button
            onClick={handleStixExport}
            disabled={!activeCampaign}
            className="px-3.5 py-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:text-white hover:bg-slate-800 flex items-center space-x-1.5 transition-colors shadow-sm disabled:opacity-50"
          >
            <Download className="w-4 h-4 text-sky-400" />
            <span>STIX 2.1 Export</span>
          </button>
        </div>
      </div>

      {/* Demo Mode Notice Banner */}
      {isDemoMode && (
        <div className="p-3.5 rounded-xl border border-amber-500/40 bg-amber-500/10 text-amber-300 text-xs flex items-center justify-between">
          <div className="flex items-center space-x-2.5">
            <Sparkles className="w-4 h-4 text-amber-400 shrink-0" />
            <span>
              <strong>Competition Demo Mode Active:</strong> Viewing curated demonstration campaign topologies for evaluator review.
            </span>
          </div>
          <button
            onClick={() => setIsDemoMode(false)}
            className="text-[11px] underline font-bold hover:text-amber-200 ml-4"
          >
            Switch to Live Database
          </button>
        </div>
      )}

      {/* Campaign Selector Tabs / Empty State */}
      {activeCampaignsList.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {activeCampaignsList.map((camp) => (
            <button
              key={camp.id}
              onClick={() => setSelectedCampaignId(camp.id)}
              className={`p-4 rounded-xl border text-left transition-all ${
                selectedCampaignId === camp.id
                  ? 'border-sky-500 bg-sky-500/10 shadow-glow-blue'
                  : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className="text-[10px] font-mono font-bold uppercase text-rose-400">
                  {camp.severity || 'HIGH'}
                </span>
                <span className="text-[10px] font-mono text-slate-500">
                  {camp.total_reports_count || 1} Reports
                </span>
              </div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-white line-clamp-1">
                {camp.title}
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 line-clamp-2 mt-1">
                {camp.description}
              </p>
            </button>
          ))}
        </div>
      ) : (
        <div className="p-8 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/40 text-center space-y-3">
          <Database className="w-10 h-10 text-slate-500 mx-auto" />
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            No Coordinated Campaigns in Database
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 max-w-lg mx-auto">
            Coordinated campaigns emerge dynamically when citizen incident reports share matching threat indicators or semantic narrative vectors. You can enable Competition Demo Mode to inspect sample graph topologies.
          </p>
          <div className="pt-2">
            <button
              onClick={() => setIsDemoMode(true)}
              className="px-4 py-2 rounded-xl bg-sky-500 hover:bg-sky-400 text-white text-xs font-bold transition-all shadow-glow-blue"
            >
              Enable Competition Demo Mode
            </button>
          </div>
        </div>
      )}

      {/* Campaign Visual Intelligence Card */}
      {activeCampaign && (
        <div className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/70 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center space-x-2">
              <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-rose-500/10 text-rose-400 border border-rose-500/20">
                ACTIVE SYNDICATE
              </span>
              <span className="text-xs font-mono text-slate-500">ID: {activeCampaign.id}</span>
              {isDemoMode && (
                <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/10 text-amber-400 border border-amber-500/20">
                  DEMO DATA
                </span>
              )}
            </div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              {activeCampaign.title}
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 max-w-2xl">
              {activeCampaign.description}
            </p>
          </div>

          <div className="flex items-center space-x-6 border-t md:border-t-0 md:border-l border-slate-200 dark:border-slate-800 pt-4 md:pt-0 md:pl-6 shrink-0">
            <div>
              <span className="text-[10px] font-mono text-slate-500 uppercase">Estimated Loss</span>
              <p className="text-base font-extrabold text-rose-400">
                ₹{((activeCampaign.total_financial_loss || 0) / 100000).toFixed(2)} Lakhs
              </p>
            </div>
            <div>
              <span className="text-[10px] font-mono text-slate-500 uppercase">Victim Nodes</span>
              <p className="text-base font-extrabold text-teal-400">
                {activeCampaign.total_reports_count || 0}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Cytoscape Campaign Graph Canvas */}
      <CytoscapeGraph
        campaignId={activeCampaign?.id}
        isDemoMode={isDemoMode}
      />
    </div>
  );
};
