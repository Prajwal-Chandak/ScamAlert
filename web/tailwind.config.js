/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f0f7ff',
          100: '#e0effe',
          200: '#bae0fd',
          300: '#7cc5fb',
          400: '#38a5f8',
          500: '#0ea5e9', // Electric Cyan/Blue
          600: '#0284c7',
          700: '#0369a1',
          800: '#075985',
          900: '#0c4a6e',
          950: '#082f49',
        },
        cyber: {
          midnight: '#070b14', // Deepest background
          card: '#0f172a',     // Card surface
          cardHover: '#1e293b',
          border: '#1e293b',
          borderHighlight: '#334155',
          textMuted: '#94a3b8',
          blue: '#38bdf8',     // Primary telemetry blue
          teal: '#14b8a6',     // Verified intelligence / Safe
          amber: '#f59e0b',    // Suspicious / Warning
          red: '#f43f5e',      // Critical threat / High-risk
          purple: '#a855f7',   // Campaign correlation
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      boxShadow: {
        'glow-blue': '0 0 20px -5px rgba(56, 189, 248, 0.25)',
        'glow-teal': '0 0 20px -5px rgba(20, 184, 166, 0.25)',
        'glow-amber': '0 0 20px -5px rgba(245, 158, 11, 0.25)',
        'glow-red': '0 0 20px -5px rgba(244, 63, 94, 0.25)',
      }
    },
  },
  plugins: [],
}
