---
# Setup Guide for b33ko Mobile App
Quick setup with zero configuration needed
---

## Quick Start (2-minute setup)

\`\`\`bash
# 1. Install dependencies
cd /home/suts/b33ko-hark/web-engineering/b33ko-mobile-skill
npm install

# 2. Start development server
npm run dev

# 3. Open in browser
# Visit: http://localhost:5173
\`\`\`

## Build for Production

\`\`\`bash
# Build the app
npm run build

# Preview production build
npm run preview
\`\`\`

## What's Included

### Core Features
- 2-column Bento Grid dashboard
- 103 skills across 17 categories
- 3D bee mascot with accessories
- Micro-interactions with Framer Motion
- Mobile-first responsive design

### Screens
1. **Home Dashboard** - 8 skill cards + bottom feature card
2. **Catalog** - All 103 skills grouped by category

### Design System
- Warm cream background (#FAF6F0)
- Honey-gold accents (#FFC800)
- Pastel card colors (sage, periwinkle, honey, coral, cyan, peach)
- Rounded 30px bento cards
- Clean sans-serif typography

## Project Structure

\`\`\`
b33ko-mobile-skill/
├── public/
│   └── index.html
├── src/
│   ├── App.tsx
│   ├── main.tsx
│   ├── components/
│   │   └── BeeMascot.tsx
│   ├── pages/
│   │   ├── HomeScreen.tsx
│   │   └── CatalogScreen.tsx
│   └── styles/
│       └── global.css
├── package.json
├── tailwind.config.js
├── tsconfig.app.json
└── vite.config.ts
\`\`\`

## Deployment

### Vercel
\`\`\`bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel
\`\`\`

### Netlify
\`\`\`bash
# Build
npm run build

# Drag dist/ folder into Netlify dashboard
\`\`\`

## Development Notes

- The bee mascot uses SVG with Framer Motion animations
- Cards have active:scale-[0.98] tap effects
- Bottom nav has smooth transitions
- All styling uses Tailwind utility classes

## Troubleshooting

**Port 5173 already in use**
\`\`\`bash
npm run dev --port 5174
\`\`\`

**TypeScript errors**
\`\`\`bash
# Check types
npx tsc --noEmit

# Fix import paths
# Ensure tsconfig.app.json has correct include paths
\`\`\`