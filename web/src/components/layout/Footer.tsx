import React from 'react';
import { ShieldAlert, ExternalLink, Lock, FileCheck, PhoneCall, Heart } from 'lucide-react';
import { Link } from 'react-router-dom';

export const Footer: React.FC = () => {
  return (
    <footer className="border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-slate-600 dark:text-slate-400 text-xs">
      {/* Helpline Advisory Highlight */}
      <div className="bg-gradient-to-r from-sky-950 via-slate-900 to-indigo-950 border-b border-sky-900/40 py-4 px-4 sm:px-6 lg:px-8 text-white">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-lg bg-rose-500/20 border border-rose-500/40 text-rose-400">
              <PhoneCall className="w-5 h-5 animate-pulse" />
            </div>
            <div>
              <p className="font-bold text-sm tracking-wide">
                Victim of an ongoing financial cyber fraud?
              </p>
              <p className="text-xs text-slate-300">
                Immediately call the National Cyber Crime Reporting Portal toll-free helpline within the Golden Hour to freeze mule accounts.
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-3">
            <a
              href="tel:1930"
              className="px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-500 text-white font-mono font-bold text-sm tracking-widest shadow-glow-red transition-colors"
            >
              DIAL 1930
            </a>
            <a
              href="https://cybercrime.gov.in"
              target="_blank"
              rel="noopener noreferrer"
              className="px-3.5 py-2 rounded-lg border border-slate-700 bg-slate-800/80 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center space-x-1.5 transition-colors"
            >
              <span>cybercrime.gov.in</span>
              <ExternalLink className="w-3.5 h-3.5 text-slate-400" />
            </a>
          </div>
        </div>
      </div>

      {/* Main Footer Links */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="space-y-3 md:col-span-1">
          <div className="flex items-center space-x-2">
            <ShieldAlert className="w-5 h-5 text-sky-400" />
            <span className="font-bold text-slate-900 dark:text-white tracking-tight text-sm">
              ScamAlert Early Warning
            </span>
          </div>
          <p className="text-slate-500 dark:text-slate-400 text-xs leading-relaxed">
            Community-powered digital fraud intelligence platform correlating threats, neutralizing syndicated campaigns, and protecting citizens through explainable AI.
          </p>
          <div className="flex items-center space-x-2 text-[11px] text-slate-400">
            <Lock className="w-3.5 h-3.5 text-teal-400" />
            <span>Zero-Knowledge Indicator Masking Active</span>
          </div>
        </div>

        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-slate-200 mb-3">
            Threat Tools
          </h4>
          <ul className="space-y-2">
            <li>
              <Link to="/checker" className="hover:text-sky-400 transition-colors">
                Multimodal Scam Checker
              </Link>
            </li>
            <li>
              <Link to="/report" className="hover:text-sky-400 transition-colors">
                Anonymous Incident Report
              </Link>
            </li>
            <li>
              <Link to="/threats" className="hover:text-sky-400 transition-colors">
                Live Indicator Telemetry
              </Link>
            </li>
            <li>
              <Link to="/campaigns" className="hover:text-sky-400 transition-colors">
                Syndicate Campaign Graph
              </Link>
            </li>
          </ul>
        </div>

        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-slate-200 mb-3">
            Intelligence & Specs
          </h4>
          <ul className="space-y-2">
            <li>
              <a
                href="http://127.0.0.1:8000/docs"
                target="_blank"
                rel="noreferrer"
                className="hover:text-sky-400 transition-colors flex items-center space-x-1"
              >
                <span>FastAPI Swagger OpenAPI</span>
                <ExternalLink className="w-3 h-3 text-slate-400" />
              </a>
            </li>
            <li>
              <span className="text-slate-400">Vector Embeddings: pgvector (384-dim)</span>
            </li>
            <li>
              <span className="text-slate-400">Explainability: Layer-wise Risk Scoring</span>
            </li>
            <li>
              <span className="text-slate-400">Correlation: Cytoscape Force-Directed</span>
            </li>
          </ul>
        </div>

        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-slate-200 mb-3">
            Institutional Trust
          </h4>
          <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
            Engineered with strict adherence to Indian IT Act 2000 & Digital Personal Data Protection (DPDP) Act 2023 guidelines. Indicators are automatically scrubbed of personal identifiable numbers.
          </p>
          <div className="mt-3 flex items-center space-x-1.5 text-slate-400 font-mono text-[11px]">
            <FileCheck className="w-4 h-4 text-emerald-400" />
            <span>DPDP Compliant Masking</span>
          </div>
        </div>
      </div>

      <div className="border-t border-slate-200 dark:border-slate-800/80 py-4 px-4 sm:px-6 lg:px-8 text-center text-[11px] text-slate-500 dark:text-slate-400 flex flex-col sm:flex-row items-center justify-between max-w-7xl mx-auto">
        <p>© 2026 ScamAlert Cyber Intelligence System. Open defense platform for citizen safety.</p>
        <p className="mt-1 sm:mt-0 flex items-center">
          Built with <Heart className="w-3 h-3 text-rose-500 mx-1 fill-rose-500" /> for National Cyber Resilience
        </p>
      </div>
    </footer>
  );
};
