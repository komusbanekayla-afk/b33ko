---
name: b33ko-mobile-assistant
description: Mobile-first AI personal assistant super-app with warm bento-grid aesthetic, bee mascot, and full skill catalog
category: productivity
tags:
  - ai-agent
  - mobile-app
  - assistant
  - react
  - skills
  - ui-library
---

# b33ko — Mobile-First AI Assistant

## Overview
A warm, playful AI personal assistant super-app built with React, Tailwind CSS, and Framer Motion. Features a 3D bee mascot wearing black sunglasses in a glossy iPhone-style design.

## Technical Architecture

### Tech Stack
- React 18 + TypeScript
- Tailwind CSS (custom design tokens)
- Framer Motion (micro-interactions)
- Lucide React (icons)
- React Router DOM
- Vite (bundler)

### Project Structure
```
b33ko/
├── src/
│   ├── components/          # Reusable UI components
│   │   └── BeeMascot.tsx    # 3D bee SVG with accessories
│   ├── pages/               # Screen components
│   │   ├── HomeScreen.tsx   # 2-column bento grid dashboard
│   │   └── CatalogScreen.tsx # All 103 skills by category
│   ├── styles/              # Global CSS with Tailwind
│   ├── App.tsx              # Main app with navigation
│   └── main.tsx             # Entry point
├── public/
│   ├── index.html           # Mobile viewport HTML
│   └── favicon.svg          # Bee favicon
├── package.json
├── tailwind.config.js
├── postcss.config.js
├── vite.config.ts
└── tsconfig.app.json
```

## Design System (Tailwind Tokens)

### Colors
```css
bg-cream: #FAF6F0      /* App background */
text-ink: #141414      /* Primary text */
text-muted: #5C564E    /* Secondary text */
bee-gold: #FFC800      /* Bee primary stripe */
bee-amber: #FF9F00     /* Bee amber stripe */
```

### Pastel Card Colors
- sage: #CDD9CE
- periwinkle: #9CA8FF
- honey: #F9D86A
- coral: #F28F78
- cyan: #BDE3EE
- peach: #E7BE98
- soft: #F5E8D6

### Typography
- Font: Inter / SF Pro
- Headings: font-bold tracking-tight text-ink
- Subtitles: text-sm text-muted

### Spacing
- Bento border radius: rounded-[30px] (custom class `rounded-bento`)
- Card padding: p-5
- Grid gap: gap-3

## Core Screens

### Home Dashboard (2-column Bento Grid)
8 cards in responsive grid:
- **Topics** - chat for every task (sage card, chat bubble accessory)
- **Group work** - add me to a chat (periwinkle card, reaction bubbles)
- **Memory** - I remember everything about you (honey card, sticky notes)
- **Browser** - I visit websites (coral card, browser window)
- **I understand it all** - voice, photos, documents (cyan card, microphone)
- **Computer** - numbers, files, formats (sage card, laptop + calculator)
- **Reminders** - right on time (peach card, alarm clock)
- **Websites** - I build and publish them (cyan card, hard hat + hammer)

Plus a full-width "All skills" feature card at the bottom.

### Catalog Screen
All 103 skills grouped by 17 categories:
1. Looks and style
2. For you: support and health
3. Fitness and nutrition
4. Fun
5. Fortune telling
6. For parents
7. Finance
8. Home
9. Social media content
10. Handy
11. Work and clients
12. Documents
13. Learning
14. New Year
15. Getting organized
16. Monitoring
17. Reminders

### Navigation
- **Top Bar**: Menu, b33ko title with bee, Bell & Settings icons
- **Bottom Nav**: Floating pill nav with Home/Catalog tabs

## Bee Mascot Component

### Props
```typescript
{
  size?: 'xs' | 'sm' | 'md' | 'lg'  // Default: 'md'
  accessories?: string[]              // See below
  className?: string
}
```

### Available Accessories
- `sunglasses` - Glossy black sunglasses (default)
- `chef-hat` - White chef hat with gold ribbon
- `whisk` - Whisk accessory
- `chat-bubble` - White chat bubble with blue dot
- `reaction` - Yellow circle with checkmark + 3 red dots
- `sticky-note` - Yellow sticky note + pink pad
- `browser` - Browser window with globe icon
- `laptop` - Laptop + calculator
- `clock` - Red alarm clock
- `hard-hat` - Yellow hard hat
- `microphone` - Recording microphone
- `gloves` - Black work gloves
- `document` - Document icon

### Features
- Framer Motion bounce animation (y: [0, -2, 0])
- Auto-repeat infinite loop
- SVG-based with CSS variables for colors

## Setup & Development

### Quick Start
```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Open browser
# Visit: http://localhost:5173
```

### Build for Production
```bash
npm run build
npm run preview
```

### Deploy
- **Vercel**: `npm install -g vercel && vercel`
- **Netlify**: Drag `dist/` folder to dashboard

## Component Usage Examples

### BentoCard
```tsx
<BentoCard
  title="Topics"
  subtitle="a chat for every task"
  color="sage"
  mascotProp="chat-bubble"
/>
```

### BeeMascot
```tsx
<BeeMascot 
  size="sm" 
  accessories={['sunglasses', 'chef-hat', 'whisk']} 
/>
```

## Asset Files
- `public/favicon.svg` - Bee favicon for browser tabs
- `src/styles/global.css` - Tailwind entry + CSS variables
- `tailwind.config.js` - Custom color scheme and `bento` border radius
- `postcss.config.js` - PostCSS plugins configuration