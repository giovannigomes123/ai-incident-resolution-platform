/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./src/**/*.{ts,tsx}'],
  darkMode: 'class',
  theme: {
    container: {
      center: true,
      padding: '1.25rem',
    },
    extend: {
      colors: {
        bg: {
          DEFAULT: '#08090b',
          subtle: '#0c0d10',
          elevated: '#101115',
          card: '#121317',
        },
        border: {
          DEFAULT: '#1f2128',
          subtle: '#191a20',
          strong: '#2a2c35',
        },
        text: {
          DEFAULT: '#e6e6ea',
          muted: '#9ca0aa',
          subtle: '#6b6f7a',
        },
        accent: {
          DEFAULT: '#7c5cff',
          hover: '#8c70ff',
          subtle: '#1d1b3a',
        },
        sev: {
          1: '#ef4444',
          2: '#f59e0b',
          3: '#3b82f6',
          4: '#64748b',
        },
        success: '#22c55e',
        warning: '#f59e0b',
        danger: '#ef4444',
      },
      fontFamily: {
        sans: [
          'Inter',
          'system-ui',
          '-apple-system',
          'Segoe UI',
          'Roboto',
          'sans-serif',
        ],
        mono: ['JetBrains Mono', 'Menlo', 'monospace'],
      },
      boxShadow: {
        glow: '0 0 0 1px rgba(124, 92, 255, 0.4), 0 8px 32px -8px rgba(124, 92, 255, 0.3)',
        card: '0 1px 0 0 rgba(255,255,255,0.02) inset, 0 1px 2px 0 rgba(0,0,0,0.4)',
      },
      backgroundImage: {
        'grid-dark':
          'linear-gradient(to right, #1a1c22 1px, transparent 1px), linear-gradient(to bottom, #1a1c22 1px, transparent 1px)',
        'radial-fade':
          'radial-gradient(circle at 50% 0%, rgba(124, 92, 255, 0.15), transparent 60%)',
      },
      keyframes: {
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        'pulse-dot': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.4' },
        },
      },
      animation: {
        shimmer: 'shimmer 2.4s linear infinite',
        'pulse-dot': 'pulse-dot 1.6s ease-in-out infinite',
      },
    },
  },
  plugins: [],
};
