import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  Plus,
  Trash2,
  CheckCircle2,
  Lock,
  ArrowRight,
  ArrowLeft,
  ShieldAlert,
} from 'lucide-react';
import { reportService } from '../services/api';
import { ScamType, UrgencyLevel } from '../types';
import { useToast } from '../context/ToastContext';

interface IndicatorInput {
  indicator_type: string;
  raw_value: string;
}

export const ReportPage: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { success, error } = useToast();

  const [step, setStep] = useState<number>(1);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [submittedReportId, setSubmittedReportId] = useState<string | null>(null);

  // Form State
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [scamType, setScamType] = useState<ScamType>('phishing');
  const [urgencyLevel, setUrgencyLevel] = useState<UrgencyLevel>('high');
  const [financialLoss, setFinancialLoss] = useState<string>('0');
  const [incidentDate, setIncidentDate] = useState<string>(() => new Date().toISOString().split('T')[0]);
  const [isAnonymous, setIsAnonymous] = useState<boolean>(false);
  const [indicators, setIndicators] = useState<IndicatorInput[]>([
    { indicator_type: 'phone', raw_value: '' },
  ]);

  // Pre-fill if coming from CheckerPage
  useEffect(() => {
    const prefill = location.state?.prefill;
    if (prefill) {
      if (prefill.title) setTitle(prefill.title);
      if (prefill.description) setDescription(prefill.description);
      if (prefill.scam_type) setScamType(prefill.scam_type);
      if (prefill.indicators && prefill.indicators.length > 0) {
        setIndicators(prefill.indicators);
      }
    }
  }, [location.state]);

  const addIndicator = () => {
    setIndicators([...indicators, { indicator_type: 'phone', raw_value: '' }]);
  };

  const removeIndicator = (index: number) => {
    setIndicators(indicators.filter((_, i) => i !== index));
  };

  const updateIndicator = (index: number, field: 'indicator_type' | 'raw_value', val: string) => {
    const updated = [...indicators];
    updated[index][field] = val;
    setIndicators(updated);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      const validIndicators = indicators.filter((i) => i.raw_value.trim() !== '');

      const res = await reportService.submitReport({
        title,
        description,
        scam_type: scamType,
        urgency_level: urgencyLevel,
        financial_loss: parseFloat(financialLoss) || 0,
        incident_date: incidentDate,
        is_anonymous: isAnonymous,
        extracted_indicators: validIndicators,
      });

      setSubmittedReportId(res.id);
      success('Incident Lodged Successfully', `Reference ID: ${res.id}`);
    } catch (err: any) {
      console.error('Backend submission error:', err);
      const errorMsg = err.response?.data?.detail || err.message || 'Unable to lodge incident report. Please verify connection to ScamAlert API.';
      error('Report Submission Failed', typeof errorMsg === 'string' ? errorMsg : JSON.stringify(errorMsg));
    } finally {
      setIsSubmitting(false);
    }
  };

  if (submittedReportId) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center">
        <div className="p-8 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-2xl space-y-6">
          <div className="w-16 h-16 rounded-full bg-teal-500/10 border border-teal-500/30 text-teal-400 mx-auto flex items-center justify-center">
            <CheckCircle2 className="w-8 h-8" />
          </div>

          <div className="space-y-2">
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-teal-400">
              National Triage Queue
            </span>
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white">
              Incident Report Lodged
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Your report has been received and scheduled for vector clustering and moderator verification.
            </p>
          </div>

          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 font-mono text-sm border border-slate-200 dark:border-slate-800 flex items-center justify-between">
            <span className="text-slate-500">Tracking Reference:</span>
            <span className="font-bold text-sky-400">{submittedReportId}</span>
          </div>

          <div className="flex flex-col sm:flex-row gap-3 pt-2">
            <button
              onClick={() => navigate('/dashboard')}
              className="flex-1 py-2.5 rounded-xl bg-sky-600 hover:bg-sky-500 text-white font-semibold text-xs shadow-glow-blue transition-colors"
            >
              View in My Intel Dashboard
            </button>
            <button
              onClick={() => {
                setSubmittedReportId(null);
                setStep(1);
                setTitle('');
                setDescription('');
              }}
              className="py-2.5 px-4 rounded-xl border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold transition-colors"
            >
              Report Another Incident
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div className="text-center max-w-xl mx-auto space-y-2">
        <span className="text-xs font-mono font-bold uppercase tracking-widest text-sky-500">
          Community Defense
        </span>
        <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
          Report Digital Fraud Incident
        </h1>
        <p className="text-xs text-slate-600 dark:text-slate-400">
          Contribute intelligence to protect fellow citizens. Every report undergoes vector correlation to trace fraud syndicates.
        </p>
      </div>

      {/* Progress Stepper */}
      <div className="flex items-center justify-between max-w-md mx-auto text-xs font-mono">
        {[
          { num: 1, label: 'Category' },
          { num: 2, label: 'Narrative' },
          { num: 3, label: 'Indicators' },
        ].map((s) => (
          <div key={s.num} className="flex items-center space-x-2">
            <div
              className={`w-7 h-7 rounded-full flex items-center justify-center font-bold text-xs ${
                step >= s.num
                  ? 'bg-sky-500 text-white shadow-glow-blue'
                  : 'bg-slate-200 dark:bg-slate-800 text-slate-400'
              }`}
            >
              {s.num}
            </div>
            <span className={step >= s.num ? 'text-sky-400 font-semibold' : 'text-slate-500'}>
              {s.label}
            </span>
          </div>
        ))}
      </div>

      {/* Main Wizard Form Card */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/80 p-6 sm:p-8 shadow-xl">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* STEP 1: Categorization */}
          {step === 1 && (
            <div className="space-y-6">
              <div>
                <label className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 block mb-2">
                  Select Fraud Modus Operandi
                </label>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                  {[
                    { id: 'phishing', label: 'Phishing Link / SMS' },
                    { id: 'electricity_bill', label: 'Electricity Disconnection' },
                    { id: 'upi_fraud', label: 'UPI / QR Code Fraud' },
                    { id: 'loan_blackmail', label: 'Digital Arrest / Loan Extortion' },
                    { id: 'job_scam', label: 'Telegram / Job Task Scam' },
                    { id: 'investment_ponzi', label: 'Fake Trading / Ponzi' },
                  ].map((cat) => (
                    <button
                      key={cat.id}
                      type="button"
                      onClick={() => setScamType(cat.id as ScamType)}
                      className={`p-3 rounded-xl border text-left text-xs font-semibold transition-all ${
                        scamType === cat.id
                          ? 'border-sky-500 bg-sky-500/10 text-sky-400'
                          : 'border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 hover:border-slate-700'
                      }`}
                    >
                      {cat.label}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 block mb-2">
                  Urgency / Threat Severity
                </label>
                <div className="grid grid-cols-3 gap-3">
                  {[
                    { id: 'medium', label: 'Medium', color: 'border-sky-500 text-sky-400' },
                    { id: 'high', label: 'High Threat', color: 'border-amber-500 text-amber-400' },
                    { id: 'critical', label: 'Critical Ongoing', color: 'border-rose-500 text-rose-400' },
                  ].map((urg) => (
                    <button
                      key={urg.id}
                      type="button"
                      onClick={() => setUrgencyLevel(urg.id as UrgencyLevel)}
                      className={`py-2 px-3 rounded-xl border text-center text-xs font-bold uppercase tracking-wider transition-all ${
                        urgencyLevel === urg.id
                          ? `${urg.color} bg-slate-800`
                          : 'border-slate-200 dark:border-slate-800 text-slate-400'
                      }`}
                    >
                      {urg.label}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex justify-end pt-4">
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  className="px-5 py-2.5 rounded-xl bg-sky-600 hover:bg-sky-500 text-white font-semibold text-xs flex items-center space-x-1.5 transition-colors"
                >
                  <span>Continue to Narrative</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}

          {/* STEP 2: Incident Narrative */}
          {step === 2 && (
            <div className="space-y-4">
              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
                  Incident Headline
                </label>
                <input
                  type="text"
                  required
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g. Received urgent power cut SMS directing to fake APK"
                  className="w-full p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white text-xs focus:outline-none focus:border-sky-500"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
                  Chronological Narrative & Details
                </label>
                <textarea
                  rows={4}
                  required
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Describe how the perpetrator approached you, what instructions they provided, and how the interaction progressed..."
                  className="w-full p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white text-xs focus:outline-none focus:border-sky-500"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
                    Financial Loss Incurred (INR ₹)
                  </label>
                  <input
                    type="number"
                    min="0"
                    value={financialLoss}
                    onChange={(e) => setFinancialLoss(e.target.value)}
                    placeholder="0 if averted in time"
                    className="w-full p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white text-xs focus:outline-none focus:border-sky-500 font-mono"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
                    Date of Incident
                  </label>
                  <input
                    type="date"
                    value={incidentDate}
                    onChange={(e) => setIncidentDate(e.target.value)}
                    className="w-full p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white text-xs focus:outline-none focus:border-sky-500 font-mono"
                  />
                </div>
              </div>

              <div className="flex items-center justify-between pt-4">
                <button
                  type="button"
                  onClick={() => setStep(1)}
                  className="px-4 py-2 rounded-xl border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 hover:text-white text-xs flex items-center space-x-1"
                >
                  <ArrowLeft className="w-4 h-4" />
                  <span>Back</span>
                </button>
                <button
                  type="button"
                  onClick={() => setStep(3)}
                  disabled={!title || !description}
                  className="px-5 py-2.5 rounded-xl bg-sky-600 hover:bg-sky-500 text-white font-semibold text-xs flex items-center space-x-1.5 transition-colors disabled:opacity-50"
                >
                  <span>Continue to Indicators</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}

          {/* STEP 3: Indicators of Compromise (IOCs) & Privacy */}
          {step === 3 && (
            <div className="space-y-6">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                    Fraud Indicators (Phone, UPI, URL, Telegram)
                  </label>
                  <button
                    type="button"
                    onClick={addIndicator}
                    className="text-xs text-sky-500 hover:underline flex items-center space-x-1"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    <span>Add Indicator</span>
                  </button>
                </div>

                <div className="space-y-3">
                  {indicators.map((ind, idx) => (
                    <div key={idx} className="flex items-center space-x-2">
                      <select
                        value={ind.indicator_type}
                        onChange={(e) => updateIndicator(idx, 'indicator_type', e.target.value)}
                        className="p-2.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-xs font-mono text-slate-900 dark:text-white"
                      >
                        <option value="phone">Phone Number</option>
                        <option value="upi_id">UPI ID / VPA</option>
                        <option value="url">Phishing URL</option>
                        <option value="domain">Domain Name</option>
                        <option value="telegram_handle">Telegram Handle</option>
                      </select>
                      <input
                        type="text"
                        value={ind.raw_value}
                        onChange={(e) => updateIndicator(idx, 'raw_value', e.target.value)}
                        placeholder="e.g. +91 98765 43210 or fraud@ybl"
                        className="flex-1 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-xs font-mono text-slate-900 dark:text-white"
                      />
                      {indicators.length > 1 && (
                        <button
                          type="button"
                          onClick={() => removeIndicator(idx)}
                          className="p-2.5 text-slate-400 hover:text-rose-400"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Privacy Consent Checkbox */}
              <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 space-y-3">
                <label className="flex items-start space-x-3 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={isAnonymous}
                    onChange={(e) => setIsAnonymous(e.target.checked)}
                    className="mt-0.5 rounded text-sky-600 focus:ring-sky-500"
                  />
                  <span className="text-xs text-slate-600 dark:text-slate-300">
                    <strong className="text-slate-900 dark:text-white">Submit Anonymously:</strong>{' '}
                    Do not link this report with my public user profile or verified reputation score.
                  </span>
                </label>
                <div className="flex items-center space-x-1.5 text-[11px] text-teal-400 font-mono">
                  <Lock className="w-3.5 h-3.5" />
                  <span>Indicators will be automatically scrubbed according to DPDP Act 2023.</span>
                </div>
              </div>

              <div className="flex items-center justify-between pt-4">
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  className="px-4 py-2 rounded-xl border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 hover:text-white text-xs flex items-center space-x-1"
                >
                  <ArrowLeft className="w-4 h-4" />
                  <span>Back</span>
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-sky-600 to-teal-500 hover:from-sky-500 hover:to-teal-400 text-white font-bold text-xs uppercase tracking-wider shadow-glow-blue flex items-center space-x-1.5 transition-all disabled:opacity-50"
                >
                  <ShieldAlert className="w-4 h-4" />
                  <span>{isSubmitting ? 'Submitting to Triage...' : 'Lodge Incident Report'}</span>
                </button>
              </div>
            </div>
          )}
        </form>
      </div>
    </div>
  );
};
