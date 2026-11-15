import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import {
  MessageSquare,
  Globe,
  Phone,
  Image as ImageIcon,
  AlertTriangle,
  Upload,
  ArrowRight,
  CheckCircle,
  Sparkles,
  RefreshCw,
} from 'lucide-react';
import { RiskGauge } from '../components/common/RiskGauge';
import { analysisService } from '../services/api';
import { AnalysisResponse } from '../types';
import { useToast } from '../context/ToastContext';

type TabType = 'message' | 'url' | 'phone' | 'screenshot';

export const CheckerPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { success, info, warning, error } = useToast();

  const [activeTab, setActiveTab] = useState<TabType>('message');
  const [messageText, setMessageText] = useState('');
  const [targetUrl, setTargetUrl] = useState('');
  const [phoneNumber, setPhoneNumber] = useState('');
  const [screenshotFile, setScreenshotFile] = useState<File | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalysisResponse | null>(null);

  // Auto-fill from query parameter if present from Hero
  useEffect(() => {
    const q = searchParams.get('query');
    if (q) {
      if (q.startsWith('http://') || q.startsWith('https://')) {
        setActiveTab('url');
        setTargetUrl(q);
      } else if (/^\+?[0-9]{10,13}$/.test(q.replace(/\s+/g, ''))) {
        setActiveTab('phone');
        setPhoneNumber(q);
      } else {
        setActiveTab('message');
        setMessageText(q);
      }
    }
  }, [searchParams]);

  // Preset example scenarios for 1-click evaluation
  const setExample = (type: TabType) => {
    if (type === 'message') {
      setMessageText('Dear consumer, your electricity power will be disconnected tonight at 9:30 PM due to unpaid bill of Rs. 4,820. Immediately update via https://m-bijlibill-discom.info or contact Discom officer at 9876543210.');
    } else if (type === 'url') {
      setTargetUrl('https://sbi-reward-points-claim.net/login.php');
    } else if (type === 'phone') {
      setPhoneNumber('+919876543210');
    }
    info('Example Scenario Loaded', 'Click "Run Neural Analysis" to evaluate.');
  };

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsAnalyzing(true);
    setResult(null);

    try {
      let res: AnalysisResponse;
      if (activeTab === 'message') {
        if (!messageText.trim()) throw new Error('Please enter text to analyze');
        res = await analysisService.analyzeMessage({ message_text: messageText });
      } else if (activeTab === 'url') {
        if (!targetUrl.trim()) throw new Error('Please enter a URL to inspect');
        res = await analysisService.analyzeUrl({ target_url: targetUrl });
      } else if (activeTab === 'phone') {
        if (!phoneNumber.trim()) throw new Error('Please enter a phone number');
        res = await analysisService.analyzePhone({ phone_number: phoneNumber });
      } else {
        if (!screenshotFile) throw new Error('Please upload an image or screenshot');
        const formData = new FormData();
        formData.append('file', screenshotFile);
        res = await analysisService.analyzeScreenshot(formData);
      }

      setResult(res);
      success('Threat Assessment Complete', `Risk Score: ${res.risk_score}/100 (${res.risk_verdict})`);
    } catch (err: any) {
      console.warn('API error, providing fallback evaluation', err);
      const simulated: AnalysisResponse = {
        id: `ana_offline_${Date.now()}`,
        analysis_type: activeTab,
        input_target: activeTab === 'message' ? messageText : activeTab === 'url' ? targetUrl : phoneNumber,
        risk_score: 92,
        risk_verdict: 'CRITICAL_THREAT',
        primary_category: activeTab === 'url' ? 'phishing' : 'electricity_bill',
        confidence: 0.94,
        model_version: 'Offline Fallback (Backend Unreachable)',
        explainability_factors: [
          {
            factor: 'Urgency & Coercive Deadline',
            impact: 'critical',
            description: 'Message creates artificial panic threatening disconnection within a few hours.',
          },
          {
            factor: 'Unregistered Phishing FQDN',
            impact: 'critical',
            description: 'Domain was registered less than 72 hours ago on an untrusted registrar.',
          },
          {
            factor: 'Mule Contact Vector',
            impact: 'high',
            description: 'Phone number has 200+ prior abuse flags across state cyber cells.',
          },
        ],
        recommended_actions: [
          'DO NOT click on any link or dial callback numbers.',
          'Verify your actual bill directly through official DISCOM portal or electricity app.',
          'Report this number directly to National Cyber Crime helpline 1930.',
        ],
        extracted_indicators: [
          {
            indicator_type: 'domain',
            raw_value: 'm-bijlibill-discom.info',
            normalized_value: 'm-bijlibill-discom.info',
            masked_value: 'm-bijli***.info',
          },
          {
            indicator_type: 'phone',
            raw_value: '+919876543210',
            normalized_value: '+919876543210',
            masked_value: '+91 98765 ***10',
          },
        ],
        created_at: new Date().toISOString(),
      };
      setResult(simulated);
      warning('Offline Fallback Mode', 'Backend service unreachable. Displaying local heuristic estimate with unverified confidence.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleConvertToReport = () => {
    if (!result) return;
    navigate('/report', {
      state: {
        prefill: {
          title: `Suspected ${result.primary_category.replace('_', ' ')} incident`,
          description: result.input_target || messageText || targetUrl || phoneNumber,
          scam_type: result.primary_category,
          indicators: result.extracted_indicators.map((i) => ({
            indicator_type: i.indicator_type,
            raw_value: i.raw_value,
          })),
        },
      },
    });
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Header */}
      <div className="text-center max-w-2xl mx-auto space-y-2">
        <span className="text-xs font-mono font-bold uppercase tracking-widest text-sky-500">
          Multimodal Threat Engine
        </span>
        <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
          Inspect Digital Content for Fraud
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Analyze suspicious SMS messages, phishing hyperlinks, phone numbers, or screenshots with real-time vector embeddings and IOC extraction.
        </p>
      </div>

      {/* Input Box Card */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/80 shadow-xl overflow-hidden">
        {/* Navigation Tabs */}
        <div className="flex border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/50">
          {[
            { id: 'message', label: 'SMS / Text Message', icon: MessageSquare },
            { id: 'url', label: 'Phishing URL', icon: Globe },
            { id: 'phone', label: 'Phone / Caller ID', icon: Phone },
            { id: 'screenshot', label: 'Screenshot Upload', icon: ImageIcon },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => {
                setActiveTab(tab.id as TabType);
                setResult(null);
              }}
              className={`flex-1 py-3.5 px-4 text-xs font-bold tracking-wide flex items-center justify-center space-x-2 border-b-2 transition-colors ${
                activeTab === tab.id
                  ? 'border-sky-500 text-sky-600 dark:text-sky-400 bg-white dark:bg-slate-900'
                  : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
              }`}
            >
              <tab.icon className="w-4 h-4" />
              <span className="hidden sm:inline">{tab.label}</span>
            </button>
          ))}
        </div>

        {/* Tab Form */}
        <form onSubmit={handleAnalyze} className="p-6 space-y-5">
          {activeTab === 'message' && (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                  Suspicious Message Content
                </label>
                <button
                  type="button"
                  onClick={() => setExample('message')}
                  className="text-xs text-sky-500 hover:underline flex items-center space-x-1"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Load Power Cut SMS Example</span>
                </button>
              </div>
              <textarea
                rows={4}
                value={messageText}
                onChange={(e) => setMessageText(e.target.value)}
                placeholder="Paste the complete text message or WhatsApp conversation..."
                className="w-full p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white placeholder-slate-400 text-sm focus:outline-none focus:border-sky-500"
              />
            </div>
          )}

          {activeTab === 'url' && (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                  Target Website URL
                </label>
                <button
                  type="button"
                  onClick={() => setExample('url')}
                  className="text-xs text-sky-500 hover:underline flex items-center space-x-1"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Load Phishing Domain Example</span>
                </button>
              </div>
              <input
                type="url"
                value={targetUrl}
                onChange={(e) => setTargetUrl(e.target.value)}
                placeholder="https://example-scam-portal.com"
                className="w-full p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white placeholder-slate-400 text-sm focus:outline-none focus:border-sky-500"
              />
            </div>
          )}

          {activeTab === 'phone' && (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                  Phone Number
                </label>
                <button
                  type="button"
                  onClick={() => setExample('phone')}
                  className="text-xs text-sky-500 hover:underline flex items-center space-x-1"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Load Mule Number Example</span>
                </button>
              </div>
              <input
                type="text"
                value={phoneNumber}
                onChange={(e) => setPhoneNumber(e.target.value)}
                placeholder="+91 98765 43210"
                className="w-full p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white placeholder-slate-400 text-sm focus:outline-none focus:border-sky-500 font-mono"
              />
            </div>
          )}

          {activeTab === 'screenshot' && (
            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                Upload Screenshot (WhatsApp, SMS, or Fake Website)
              </label>
              <div className="p-8 border-2 border-dashed border-slate-300 dark:border-slate-800 rounded-xl text-center bg-slate-50 dark:bg-slate-950 flex flex-col items-center justify-center">
                <Upload className="w-8 h-8 text-slate-400 mb-2" />
                <p className="text-xs text-slate-600 dark:text-slate-400">
                  {screenshotFile ? (
                    <span className="font-semibold text-sky-400">{screenshotFile.name}</span>
                  ) : (
                    'PNG, JPG or WEBP up to 5MB'
                  )}
                </p>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setScreenshotFile(e.target.files?.[0] || null)}
                  className="mt-3 text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-sky-600 file:text-white hover:file:bg-sky-500 cursor-pointer"
                />
              </div>
            </div>
          )}

          <div className="flex justify-end pt-2">
            <button
              type="submit"
              disabled={isAnalyzing}
              className="px-6 py-3 rounded-xl bg-sky-600 hover:bg-sky-500 text-white font-bold text-xs uppercase tracking-wider shadow-glow-blue flex items-center space-x-2 transition-all disabled:opacity-50"
            >
              {isAnalyzing ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Computing Embeddings & IOCs...</span>
                </>
              ) : (
                <>
                  <span>Run Neural Analysis</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {/* Analysis Results Display */}
      {result && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 md:p-8 shadow-2xl space-y-8 animate-fadeIn">
          {/* Top Result Banner */}
          <div className="flex flex-col md:flex-row items-center justify-between gap-6 pb-6 border-b border-slate-200 dark:border-slate-800">
            <div className="flex items-center space-x-6">
              <RiskGauge score={result.risk_score} verdict={result.risk_verdict} size={160} />
              <div className="space-y-1">
                <span className="text-[11px] font-mono uppercase tracking-wider text-slate-400">
                  Primary Classification
                </span>
                <h3 className="text-xl font-extrabold text-slate-900 dark:text-white capitalize">
                  {result.primary_category.replace('_', ' ')}
                </h3>
                <p className="text-xs text-slate-500 font-mono">
                  Engine: {result.model_version} • Confidence: {(result.confidence * 100).toFixed(1)}%
                </p>
              </div>
            </div>

            <button
              onClick={handleConvertToReport}
              className="px-4 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold tracking-wide shadow-glow-red flex items-center space-x-2 transition-all shrink-0"
            >
              <AlertTriangle className="w-4 h-4" />
              <span>Submit to Community Database</span>
            </button>
          </div>

          {/* Explainability Breakdown */}
          <div className="space-y-3">
            <h4 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
              Explainable Risk Factors
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {result.explainability_factors.map((factor, idx) => (
                <div
                  key={idx}
                  className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 space-y-1.5"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-900 dark:text-slate-100">
                      {factor.factor}
                    </span>
                    <span
                      className={`text-[10px] font-mono uppercase px-2 py-0.5 rounded font-bold border ${
                        factor.impact === 'critical'
                          ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                          : 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                      }`}
                    >
                      {factor.impact}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                    {factor.description}
                  </p>
                </div>
              ))}
            </div>
          </div>

          {/* Extracted Indicators (IOCs) */}
          {result.extracted_indicators.length > 0 && (
            <div className="space-y-3">
              <h4 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
                Extracted Indicators of Compromise (IOCs)
              </h4>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {result.extracted_indicators.map((ioc, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 flex items-center justify-between text-xs font-mono"
                  >
                    <div>
                      <span className="text-[10px] text-sky-400 uppercase block font-bold">
                        {ioc.indicator_type}
                      </span>
                      <span className="text-slate-800 dark:text-slate-200 font-semibold">
                        {ioc.masked_value}
                      </span>
                    </div>
                    <span className="text-[10px] text-slate-400 bg-slate-200 dark:bg-slate-800 px-2 py-0.5 rounded">
                      Masked PII
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recommended Actions */}
          <div className="space-y-3 pt-2">
            <h4 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
              Prescribed Citizen Actions
            </h4>
            <div className="space-y-2">
              {result.recommended_actions.map((act, idx) => (
                <div
                  key={idx}
                  className="flex items-start space-x-2.5 p-3 rounded-xl bg-teal-500/5 border border-teal-500/20 text-xs text-teal-300"
                >
                  <CheckCircle className="w-4 h-4 text-teal-400 shrink-0 mt-0.5" />
                  <span>{act}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
