import React from 'react';
import { LucideIcon, TrendingUp, TrendingDown } from 'lucide-react';

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  trend?: {
    value: string;
    isUpward: boolean;
    isGood?: boolean; // if upward trend is positive or negative
  };
  accentColor?: 'blue' | 'teal' | 'amber' | 'red' | 'purple';
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  accentColor = 'blue',
}) => {
  const colorMap = {
    blue: {
      bg: 'bg-sky-500/10 text-sky-400 border-sky-500/20',
      iconText: 'text-sky-400',
      glow: 'hover:border-sky-500/40',
    },
    teal: {
      bg: 'bg-teal-500/10 text-teal-400 border-teal-500/20',
      iconText: 'text-teal-400',
      glow: 'hover:border-teal-500/40',
    },
    amber: {
      bg: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
      iconText: 'text-amber-400',
      glow: 'hover:border-amber-500/40',
    },
    red: {
      bg: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
      iconText: 'text-rose-400',
      glow: 'hover:border-rose-500/40',
    },
    purple: {
      bg: 'bg-purple-500/10 text-purple-400 border-purple-500/20',
      iconText: 'text-purple-400',
      glow: 'hover:border-purple-500/40',
    },
  };

  const scheme = colorMap[accentColor];

  return (
    <div
      className={`relative p-5 rounded-xl border border-slate-200 dark:border-slate-800/80 bg-white dark:bg-slate-900/60 backdrop-blur-sm transition-all duration-200 shadow-sm ${scheme.glow}`}
    >
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
            {title}
          </p>
          <p className="text-2xl font-bold font-mono tracking-tight text-slate-900 dark:text-white">
            {value}
          </p>
        </div>
        <div className={`p-2.5 rounded-lg border ${scheme.bg}`}>
          <Icon className={`w-5 h-5 ${scheme.iconText}`} />
        </div>
      </div>

      <div className="mt-4 flex items-center justify-between text-xs">
        {trend && (
          <div
            className={`flex items-center font-medium ${
              trend.isGood ?? !trend.isUpward
                ? 'text-emerald-500 dark:text-emerald-400'
                : 'text-rose-500 dark:text-rose-400'
            }`}
          >
            {trend.isUpward ? (
              <TrendingUp className="w-3.5 h-3.5 mr-1" />
            ) : (
              <TrendingDown className="w-3.5 h-3.5 mr-1" />
            )}
            <span>{trend.value}</span>
            <span className="text-slate-400 ml-1 font-normal">vs prev 7d</span>
          </div>
        )}
        {subtitle && (
          <span className="text-slate-500 dark:text-slate-400 truncate ml-auto">
            {subtitle}
          </span>
        )}
      </div>
    </div>
  );
};
