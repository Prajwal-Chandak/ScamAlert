import React from 'react';
import { RiskVerdict } from '../../types';

interface RiskGaugeProps {
  score: number; // 0 to 100
  verdict?: RiskVerdict;
  size?: number; // width & height in px
  showLabel?: boolean;
}

export const RiskGauge: React.FC<RiskGaugeProps> = ({
  score,
  verdict,
  size = 180,
  showLabel = true,
}) => {
  const strokeWidth = 14;
  const radius = (size - strokeWidth * 2) / 2;
  const circumference = 2 * Math.PI * radius;
  // Semi-circle or 240 degree gauge: let's use a 240 deg arc
  const arcLength = circumference * 0.75;
  const strokeDashoffset = arcLength - (arcLength * Math.min(Math.max(score, 0), 100)) / 100;

  // Determine color scheme based on score
  let strokeColor = '#14b8a6'; // Safe / Benign teal
  let glowColor = 'rgba(20, 184, 166, 0.4)';
  let verdictText = 'LOW RISK / BENIGN';
  let badgeBg = 'bg-teal-500/10 text-teal-400 border-teal-500/30';

  if (score >= 80) {
    strokeColor = '#f43f5e'; // Critical threat red
    glowColor = 'rgba(244, 63, 94, 0.45)';
    verdictText = 'CRITICAL THREAT';
    badgeBg = 'bg-rose-500/10 text-rose-400 border-rose-500/30';
  } else if (score >= 50) {
    strokeColor = '#f59e0b'; // Suspicious amber
    glowColor = 'rgba(245, 158, 11, 0.45)';
    verdictText = 'HIGH RISK / SUSPICIOUS';
    badgeBg = 'bg-amber-500/10 text-amber-400 border-amber-500/30';
  } else if (score >= 25) {
    strokeColor = '#38bdf8'; // Caution blue
    glowColor = 'rgba(56, 189, 248, 0.4)';
    verdictText = 'MODERATE CAUTION';
    badgeBg = 'bg-sky-500/10 text-sky-400 border-sky-500/30';
  }

  if (verdict) {
    verdictText = verdict.replace('_', ' ');
  }

  return (
    <div className="flex flex-col items-center justify-center">
      <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
        <svg
          width={size}
          height={size}
          className="transform -rotate-[135deg]"
          style={{ filter: `drop-shadow(0 0 10px ${glowColor})` }}
        >
          {/* Background Track */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke="currentColor"
            className="text-slate-200 dark:text-slate-800"
            strokeWidth={strokeWidth}
            strokeDasharray={`${arcLength} ${circumference}`}
            strokeLinecap="round"
          />
          {/* Value Progress Arc */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke={strokeColor}
            strokeWidth={strokeWidth}
            strokeDasharray={`${arcLength} ${circumference}`}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            className="transition-all duration-1000 ease-out"
          />
        </svg>

        {/* Center Readout */}
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center select-none">
          <span className="text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white font-mono">
            {score}
          </span>
          <span className="text-[11px] uppercase tracking-widest text-slate-500 dark:text-slate-400 font-semibold mt-0.5">
            Risk Score
          </span>
        </div>
      </div>

      {showLabel && (
        <div className="mt-2 text-center">
          <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold border tracking-wider uppercase ${badgeBg}`}>
            {verdictText}
          </span>
        </div>
      )}
    </div>
  );
};
