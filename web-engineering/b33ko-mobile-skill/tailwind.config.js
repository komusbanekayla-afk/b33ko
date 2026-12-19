/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // B33KO Official Brand Colors
        'b33ko-black': '#050505',
        'b33ko-ink': '#111111',
        'b33ko-honey': '#ffca05',
        'b33ko-honey-deep': '#f2a900',
        'b33ko-white': '#fffefa',
        'b33ko-cream': '#fffaf0',
        'b33ko-muted': '#6d6a62',
        'b33ko-border': '#eee6d5',
        
        // Functional pastel tiles from B33KO dashboard
        'b33ko-mint': '#baf2d2',
        'b33ko-blue': '#b9dcf7',
        'b33ko-lilac': '#e4c9f7',
        'b33ko-green': '#bdebd1',
        'b33ko-purple': '#d8b6f2',
        'b33ko-yellow': '#ffe36a',
        
        // Legacy/compat colors
        'cream': '#fffaf0',
        'ink': '#111111',
        'muted': '#6d6a62',
        'primary': '#050505',
        'accent': '#ffca05',
        'bee-gold': '#ffca05',
        'bee-amber': '#f2a900',
        
        // Card colors
        'sage': '#fffaf0',
        'periwinkle': '#b9dcf7',
        'honey': '#ffca05',
        'coral': '#f2a900',
        'cyan': '#b9dcf7',
        'peach': '#bdebd1',
        'soft': '#fffaf0',
      },
      fontFamily: {
        'sans': ['Inter', 'SF Pro Text', 'system-ui', 'sans-serif'],
      },
      borderRadius: {
        'bento': '30px',
      },
      boxShadow: {
        'b33ko-card': '0 8px 22px rgba(44, 31, 0, 0.10)',
        'b33ko-honey': '0 5px 16px rgba(255, 194, 0, 0.24)',
      },
      animation: {
        'pulse-gold': 'pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
    },
  },
  plugins: [],
}