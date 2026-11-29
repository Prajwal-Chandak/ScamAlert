import React from 'react';

interface BrandLogoProps {
  size?: 'sm' | 'md' | 'lg';
  showWordmark?: boolean;
  subtitle?: string;
}

/**
 * Official ScamAlert Brand Identity Component.
 * Combines a protective geometric shield with an interconnected hexagonal intelligence network.
 */
export const BrandLogo: React.FC<BrandLogoProps> = ({
  size = 'md',
  showWordmark = true,
  subtitle = 'Fraud Intelligence',
}) => {
  const iconDims =
    size === 'sm' ? 'w-8 h-8' : size === 'lg' ? 'w-12 h-12' : 'w-10 h-10';
  const textSize =
    size === 'sm' ? 'text-base' : size === 'lg' ? 'text-2xl' : 'text-lg';

  return (
    <div className="inline-flex items-center space-x-3 select-none">
      <div className={`${iconDims} shrink-0 relative flex items-center justify-center`}>
        <svg
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 128 128"
          className="w-full h-full drop-shadow-sm"
          fill="none"
          aria-hidden="true"
        >
          <defs>
            <linearGradient id="saShieldStroke" x1="20" y1="12" x2="108" y2="116" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#14B8A6" />
              <stop offset="55%" stopColor="#10B981" />
              <stop offset="100%" stopColor="#2563EB" />
            </linearGradient>
            <linearGradient id="saShieldFill" x1="24" y1="16" x2="104" y2="112" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#0F1D2E" />
              <stop offset="100%" stopColor="#0B1220" />
            </linearGradient>
          </defs>
          <path
            d="M64 10 L108 26 V60 C108 87.5 89 109.5 64 118 C39 109.5 20 87.5 20 60 V26 L64 10 Z"
            fill="url(#saShieldFill)"
            stroke="url(#saShieldStroke)"
            strokeWidth="5"
            strokeLinejoin="round"
          />
          <polygon
            points="64,34 86,47 86,73 64,86 42,73 42,47"
            stroke="url(#saShieldStroke)"
            strokeWidth="3.2"
            strokeLinejoin="round"
            fill="none"
          />
          <circle cx="64" cy="34" r="4" fill="#14B8A6" />
          <circle cx="86" cy="47" r="4" fill="#14B8A6" />
          <circle cx="86" cy="73" r="4" fill="#10B981" />
          <circle cx="64" cy="86" r="4" fill="#10B981" />
          <circle cx="42" cy="73" r="4" fill="#2563EB" />
          <circle cx="42" cy="47" r="4" fill="#2563EB" />
          <line x1="64" y1="47" x2="64" y2="73" stroke="#14B8A6" strokeWidth="2.8" strokeLinecap="round" />
          <line x1="52.5" y1="53.5" x2="75.5" y2="66.5" stroke="#14B8A6" strokeWidth="2.8" strokeLinecap="round" />
          <line x1="75.5" y1="53.5" x2="52.5" y2="66.5" stroke="#14B8A6" strokeWidth="2.8" strokeLinecap="round" />
          <circle cx="64" cy="60" r="5.2" fill="#10B981" />
        </svg>
      </div>

      {showWordmark && (
        <div className="leading-tight">
          <div className="flex items-center space-x-1.5">
            <span className={`${textSize} font-extrabold tracking-tight text-[#0B1220] dark:text-[#F8FAFC]`}>
              Scam<span className="text-[#2563EB] dark:text-[#14B8A6]">Alert</span>
            </span>
          </div>
          {subtitle && (
            <p className="text-[10px] text-slate-500 dark:text-slate-400 tracking-wider uppercase font-semibold">
              {subtitle}
            </p>
          )}
        </div>
      )}
    </div>
  );
};
