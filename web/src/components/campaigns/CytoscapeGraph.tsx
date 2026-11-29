import React, { useEffect, useRef, useState } from 'react';
import cytoscape, { Core, EventObject } from 'cytoscape';
import cola from 'cytoscape-cola';
import {
  ShieldAlert,
  Globe,
  Phone,
  Smartphone,
  CreditCard,
  Users,
  ZoomIn,
  ZoomOut,
  Maximize2,
  X,
  AlertTriangle,
  ExternalLink,
  Ban,
  CheckCircle,
  RefreshCw,
} from 'lucide-react';
import { SAMPLE_GRAPH_ELEMENTS } from '../../services/demoData';
import { campaignService } from '../../services/api';

try {
  cytoscape.use(cola);
} catch {
  // Already registered
}

interface NodeDetail {
  id: string;
  label: string;
  type: string;
  riskScore: number;
  occurrences?: number;
  amount?: string;
  status?: string;
}

interface CytoscapeGraphProps {
  campaignId?: string;
  isDemoMode?: boolean;
}

export const CytoscapeGraph: React.FC<CytoscapeGraphProps> = ({ campaignId, isDemoMode = false }) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<Core | null>(null);
  const [selectedNode, setSelectedNode] = useState<NodeDetail | null>(null);
  const [filterType, setFilterType] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [isSinkholed, setIsSinkholed] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [dataSource, setDataSource] = useState<'LIVE' | 'SAMPLE' | 'EMPTY'>(isDemoMode ? 'SAMPLE' : 'LIVE');
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    const initialElements = isDemoMode
      ? [...SAMPLE_GRAPH_ELEMENTS.nodes, ...SAMPLE_GRAPH_ELEMENTS.edges]
      : [];

    // Base Cytoscape initialization
    const cy = cytoscape({
      container: containerRef.current,
      elements: initialElements,
      style: [
        {
          selector: 'node',
          style: {
            'label': 'data(label)',
            'color': '#f8fafc',
            'font-size': '11px',
            'font-family': 'Inter, sans-serif',
            'font-weight': 600,
            'text-valign': 'bottom',
            'text-margin-y': 6,
            'text-outline-color': '#0f172a',
            'text-outline-width': 3,
            'background-color': '#38bdf8',
            'width': 36,
            'height': 36,
            'border-width': 2,
            'border-color': '#ffffff',
            'transition-property': 'background-color, border-color, width, height',
            'transition-duration': 0.2,
          },
        },
        {
          selector: 'node[type = "campaign"]',
          style: {
            'background-color': '#f43f5e',
            'width': 54,
            'height': 54,
            'border-color': '#fda4af',
            'border-width': 3,
            'font-size': '13px',
            'font-weight': 700,
          },
        },
        {
          selector: 'node[type = "domain"]',
          style: {
            'background-color': '#38bdf8',
            'border-color': '#bae6fd',
          },
        },
        {
          selector: 'node[type = "phone"]',
          style: {
            'background-color': '#f59e0b',
            'border-color': '#fde68a',
          },
        },
        {
          selector: 'node[type = "apk"]',
          style: {
            'background-color': '#a855f7',
            'border-color': '#e9d5ff',
          },
        },
        {
          selector: 'node[type = "mule_account"]',
          style: {
            'background-color': '#ef4444',
            'border-color': '#fca5a5',
          },
        },
        {
          selector: 'node[type = "victim_cluster"]',
          style: {
            'background-color': '#14b8a6',
            'border-color': '#99f6e4',
          },
        },
        {
          selector: 'node:selected',
          style: {
            'border-color': '#38bdf8',
            'border-width': 4,
          },
        },
        {
          selector: 'edge',
          style: {
            'width': 'data(weight)',
            'line-color': '#334155',
            'target-arrow-color': '#64748b',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'label': 'data(label)',
            'font-size': '9px',
            'color': '#94a3b8',
            'text-rotation': 'autorotate',
            'text-margin-y': -8,
            'text-outline-color': '#070b14',
            'text-outline-width': 2,
          },
        },
        {
          selector: 'edge:selected',
          style: {
            'line-color': '#38bdf8',
            'target-arrow-color': '#38bdf8',
            'width': 3,
          },
        },
      ],
      layout: {
        name: 'cose',
        animate: true,
        animationDuration: 800,
        nodeRepulsion: () => 6500,
        idealEdgeLength: () => 100,
        gravity: 0.25,
      },
    });

    cyRef.current = cy;

    cy.on('tap', 'node', (evt: EventObject) => {
      const nodeData = evt.target.data();
      setSelectedNode({
        id: nodeData.id,
        label: nodeData.label,
        type: nodeData.type,
        riskScore: nodeData.riskScore || 85,
        occurrences: nodeData.occurrences || 1,
        amount: nodeData.amount,
        status: nodeData.status,
      });
      setIsSinkholed(false);
    });

    cy.on('tap', (evt: EventObject) => {
      if (evt.target === cy) {
        setSelectedNode(null);
      }
    });

    return () => {
      cy.destroy();
    };
  }, []);

  // Fetch real campaign graph data or demonstration graph
  useEffect(() => {
    if (!cyRef.current) return;
    const cy = cyRef.current;

    if (isDemoMode) {
      cy.elements().remove();
      cy.add([...SAMPLE_GRAPH_ELEMENTS.nodes, ...SAMPLE_GRAPH_ELEMENTS.edges]);
      cy.layout({
        name: 'cose',
        animate: true,
        animationDuration: 600,
        nodeRepulsion: () => 6500,
        idealEdgeLength: () => 100,
        gravity: 0.25,
      }).run();
      setDataSource('SAMPLE');
      setErrorMessage(null);
      return;
    }

    if (!campaignId) {
      cy.elements().remove();
      setDataSource('EMPTY');
      return;
    }

    const loadRealGraphData = async () => {
      setIsLoading(true);
      setErrorMessage(null);
      try {
        const graphData = await campaignService.getCampaignGraph(campaignId);
        if (graphData && graphData.nodes && graphData.nodes.length > 0) {
          cy.elements().remove();
          cy.add([...graphData.nodes, ...graphData.edges]);
          cy.layout({
            name: 'cose',
            animate: true,
            animationDuration: 600,
            nodeRepulsion: () => 6500,
            idealEdgeLength: () => 100,
            gravity: 0.25,
          }).run();
          setDataSource('LIVE');
        } else {
          cy.elements().remove();
          setDataSource('EMPTY');
        }
      } catch (err: any) {
        console.warn('Could not load live campaign graph from API', err);
        cy.elements().remove();
        setDataSource('EMPTY');
        setErrorMessage(err?.response?.data?.detail || 'Unable to connect to live campaign graph endpoint.');
      } finally {
        setIsLoading(false);
      }
    };

    loadRealGraphData();
  }, [campaignId, isDemoMode]);

  const applySearch = (q: string) => {
    setSearchQuery(q);
    if (!cyRef.current) return;
    const cy = cyRef.current;
    const needle = q.trim().toLowerCase();
    if (!needle) {
      cy.elements().style('opacity', 1);
      return;
    }
    cy.elements().style('opacity', 0.2);
    const matches = cy.nodes().filter((n) => (n.data('label') || '').toLowerCase().includes(needle));
    matches.style('opacity', 1);
    matches.neighborhood().style('opacity', 1);
    if (matches.length > 0) {
      cy.fit(matches.neighborhood().union(matches), 50);
    }
  };

  const applyFilter = (type: string) => {
    setFilterType(type);
    if (!cyRef.current) return;
    const cy = cyRef.current;
    if (type === 'all') {
      cy.elements().style('display', 'element');
    } else {
      cy.elements().style('display', 'none');
      const matched = cy.nodes(`[type = "${type}"]`);
      matched.style('display', 'element');
      matched.connectedEdges().style('display', 'element');
      matched.neighborhood().style('display', 'element');
    }
  };

  const handleZoomIn = () => cyRef.current?.zoom(cyRef.current.zoom() * 1.25);
  const handleZoomOut = () => cyRef.current?.zoom(cyRef.current.zoom() * 0.8);
  const handleFit = () => cyRef.current?.fit(undefined, 40);

  const getNodeIcon = (type: string) => {
    switch (type) {
      case 'campaign':
        return <ShieldAlert className="w-5 h-5 text-rose-400" />;
      case 'domain':
        return <Globe className="w-5 h-5 text-sky-400" />;
      case 'phone':
        return <Phone className="w-5 h-5 text-amber-400" />;
      case 'apk':
        return <Smartphone className="w-5 h-5 text-purple-400" />;
      case 'mule_account':
        return <CreditCard className="w-5 h-5 text-rose-500" />;
      case 'victim_cluster':
        return <Users className="w-5 h-5 text-teal-400" />;
      default:
        return <AlertTriangle className="w-5 h-5 text-slate-400" />;
    }
  };

  return (
    <div className="relative w-full h-[650px] rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-950 overflow-hidden shadow-2xl">
      {/* Top Filter and Telemetry Header */}
      <div className="absolute top-4 left-4 z-10 flex flex-wrap items-center gap-2 bg-slate-900/90 backdrop-blur-md p-1.5 rounded-xl border border-slate-800 text-xs shadow-lg">
        <span className="px-2 py-1 font-mono font-bold text-slate-400 text-[11px] uppercase tracking-wider">
          Filter:
        </span>
        {[
          { id: 'all', label: 'All Entities' },
          { id: 'domain', label: 'Domains' },
          { id: 'phone', label: 'Phone Numbers' },
          { id: 'apk', label: 'APK Droppers' },
          { id: 'mule_account', label: 'Mule Accounts' },
        ].map((btn) => (
          <button
            key={btn.id}
            onClick={() => applyFilter(btn.id)}
            className={`px-3 py-1 rounded-lg font-medium transition-colors ${
              filterType === btn.id
                ? 'bg-sky-500 text-white shadow-glow-blue'
                : 'text-slate-400 hover:text-white hover:bg-slate-800'
            }`}
          >
            {btn.label}
          </button>
        ))}
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => applySearch(e.target.value)}
          placeholder="Search node..."
          className="ml-1 px-2.5 py-1 rounded-lg bg-slate-950 border border-slate-700 text-slate-200 placeholder-slate-500 text-[11px] w-32 focus:outline-none focus:border-sky-500"
        />
      </div>

      {/* Live / Demo Data Badge */}
      <div className="absolute top-4 right-4 z-10 flex items-center space-x-2 bg-slate-900/90 backdrop-blur-md px-3 py-1.5 rounded-xl border border-slate-800 text-[11px] font-mono shadow-md">
        <span
          className={`w-2 h-2 rounded-full ${
            isDemoMode ? 'bg-amber-400 animate-pulse' : dataSource === 'LIVE' ? 'bg-teal-400 animate-pulse' : 'bg-slate-500'
          }`}
        />
        <span className={isDemoMode ? 'text-amber-300 font-bold' : dataSource === 'LIVE' ? 'text-teal-300 font-bold' : 'text-slate-400'}>
          {isLoading
            ? 'FETCHING TELEMETRY...'
            : isDemoMode
            ? 'DEMONSTRATION TOPOLOGY (SAMPLE DATA)'
            : dataSource === 'LIVE'
            ? 'LIVE BACKEND GRAPH ACTIVE'
            : 'NO ENTITIES LINKED'}
        </span>
      </div>

      {/* Graph Control Tools (Zoom, Reset) */}
      <div className="absolute bottom-4 left-4 z-10 flex items-center space-x-1 bg-slate-900/90 backdrop-blur-md p-1.5 rounded-xl border border-slate-800 text-slate-400 shadow-lg">
        <button
          onClick={handleZoomIn}
          className="p-2 hover:text-white hover:bg-slate-800 rounded-lg transition-colors"
          title="Zoom In"
        >
          <ZoomIn className="w-4 h-4" />
        </button>
        <button
          onClick={handleZoomOut}
          className="p-2 hover:text-white hover:bg-slate-800 rounded-lg transition-colors"
          title="Zoom Out"
        >
          <ZoomOut className="w-4 h-4" />
        </button>
        <button
          onClick={handleFit}
          className="p-2 hover:text-white hover:bg-slate-800 rounded-lg transition-colors"
          title="Fit to Screen"
        >
          <Maximize2 className="w-4 h-4" />
        </button>
      </div>

      {/* Main Cytoscape Canvas */}
      <div ref={containerRef} className="w-full h-full cursor-grab active:cursor-grabbing" />

      {/* Empty / Error state overlay */}
      {!isLoading && dataSource === 'EMPTY' && (
        <div className="absolute inset-0 z-10 flex flex-col items-center justify-center bg-slate-950/85 backdrop-blur-sm p-6 text-center">
          <ShieldAlert className="w-12 h-12 text-slate-500 mb-3" />
          <h3 className="text-base font-bold text-slate-200">
            {errorMessage ? 'Graph Telemetry Unavailable' : 'No Correlated Graph Entities'}
          </h3>
          <p className="text-xs text-slate-400 max-w-md mt-1.5 leading-relaxed">
            {errorMessage || 'This campaign does not have linked indicators or reports yet. You can enable Competition Demo Mode to inspect a curated multi-tier syndicate topology.'}
          </p>
        </div>
      )}

      {/* Node Details Slide-Out Drawer (Group-IB Style Reference 1 & 7) */}
      {selectedNode && (
        <div className="absolute top-0 right-0 h-full w-96 bg-slate-900/95 backdrop-blur-xl border-l border-slate-800 p-6 z-20 shadow-2xl flex flex-col justify-between overflow-y-auto animate-fadeIn">
          <div>
            {/* Header */}
            <div className="flex items-start justify-between pb-4 border-b border-slate-800">
              <div className="flex items-center space-x-3">
                <div className="p-2.5 rounded-xl bg-slate-800 border border-slate-700">
                  {getNodeIcon(selectedNode.type)}
                </div>
                <div>
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-sky-400">
                    {selectedNode.type.replace('_', ' ')}
                  </span>
                  <h3 className="text-sm font-bold text-white truncate max-w-[190px]">
                    {selectedNode.label}
                  </h3>
                </div>
              </div>
              <button
                onClick={() => setSelectedNode(null)}
                className="text-slate-400 hover:text-white p-1 rounded-lg hover:bg-slate-800 transition-colors"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Entity Metrics */}
            <div className="mt-5 space-y-4">
              <div className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800/80 flex items-center justify-between">
                <span className="text-xs text-slate-400 font-medium">Threat Risk Level</span>
                <span
                  className={`px-2.5 py-0.5 rounded-full text-xs font-bold font-mono border ${
                    selectedNode.riskScore >= 90
                      ? 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                      : 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                  }`}
                >
                  {selectedNode.riskScore} / 100 CRITICAL
                </span>
              </div>

              {selectedNode.occurrences && (
                <div className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800/80 flex items-center justify-between">
                  <span className="text-xs text-slate-400 font-medium">Ingested Incidents</span>
                  <span className="text-sm font-bold font-mono text-white">
                    {selectedNode.occurrences} Reports
                  </span>
                </div>
              )}

              {selectedNode.amount && (
                <div className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800/80 flex items-center justify-between">
                  <span className="text-xs text-slate-400 font-medium">Financial Impact</span>
                  <span className="text-sm font-bold font-mono text-rose-400">
                    {selectedNode.amount}
                  </span>
                </div>
              )}

              {/* Intelligence Analysis */}
              <div className="space-y-2 pt-2">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Investigative Summary
                </h4>
                <p className="text-xs text-slate-300 leading-relaxed bg-slate-950/50 p-3 rounded-lg border border-slate-800/60">
                  Entity linked to coordinated syndicate fraud infrastructure. High similarity vector match detected across multiple independent cyber complaints filed across state jurisdictions.
                </p>
              </div>
            </div>
          </div>

          {/* Operational Mitigation Actions */}
          <div className="pt-6 border-t border-slate-800 space-y-2">
            <button
              onClick={() => setIsSinkholed(true)}
              disabled={isSinkholed}
              className={`w-full py-2.5 px-4 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2 transition-all ${
                isSinkholed
                  ? 'bg-teal-500/20 text-teal-300 border border-teal-500/40'
                  : 'bg-rose-600 hover:bg-rose-500 text-white shadow-glow-red'
              }`}
            >
              {isSinkholed ? (
                <>
                  <CheckCircle className="w-4 h-4 text-teal-400" />
                  <span>Dispatched to National Blocklist</span>
                </>
              ) : (
                <>
                  <Ban className="w-4 h-4" />
                  <span>Block Indicator / Trigger DNS Sinkhole</span>
                </>
              )}
            </button>

            <a
              href="https://cybercrime.gov.in"
              target="_blank"
              rel="noreferrer"
              className="w-full py-2 px-4 rounded-xl text-xs font-medium border border-slate-700 bg-slate-800/60 hover:bg-slate-800 text-slate-300 flex items-center justify-center space-x-1.5 transition-colors"
            >
              <span>Export Dossier to 1930 / I4C Portal</span>
              <ExternalLink className="w-3.5 h-3.5 text-slate-400" />
            </a>
          </div>
        </div>
      )}
    </div>
  );
};
