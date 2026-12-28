# Alpha Quant Academy - Web Interface

**Modern React 19 + Vite 6 Progressive Web App**

A cutting-edge educational platform for mastering Python in quantitative finance, built with the latest 2025 web technologies.

**Live site:** [https://mangeshraut712.github.io/alpha-quant-academy/](https://mangeshraut712.github.io/alpha-quant-academy/) (GitHub Pages; formerly Vercel).

## Learning Dashboard

Each checked module earns 100 XP. Each unlocked badge adds its displayed bonus once.
Unchecking a module removes its points and any bonuses it no longer qualifies for.
Progress and completion dates stay in this browser. Reset clears both.

A streak counts consecutive local dates with at least one completed module. Yesterday's
streak stays active through today. Undated completions from older versions still earn
module and track credit, but do not count toward time-based badges.

Run `node --test tests/learningDays.test.js` from `webapp` to check progress calculations.

## 🚀 Tech Stack (2025 Edition)

| Technology | Version | Purpose |
|------------|---------|---------|
| **React** | 19.0.0 | UI Framework with Concurrent Features |
| **Vite** | 6.0.5 | Next-gen Build Tool with Lightning CSS |
| **Tailwind CSS** | 3.4.17 | Utility-first CSS with Container Queries |
| **Framer Motion** | 11.15.0 | Production-grade Animations |
| **Zustand** | 5.0.2 | Lightweight State Management |
| **TanStack Query** | 5.62.0 | Data Fetching & Caching |
| **PWA** | ✓ | Offline-capable Progressive Web App |

## ✨ 2025 Features

### Architecture
- **React 19** - Concurrent rendering, Suspense, Server Components ready
- **Vite 6** - Lightning-fast HMR, ESNext target, tree-shaking
- **Zustand** - Zero-boilerplate state with persistence
- **Lightning CSS** - 10x faster CSS processing

### User Experience
- **PWA Support** - Install as native app, works offline
- **Dark Mode** - System preference + manual toggle
- **Reduced Motion** - Respects `prefers-reduced-motion`
- **View Transitions API** - Native-like page transitions (Chrome 111+)

### Performance
- **Code Splitting** - Automatic vendor chunking
- **Tree Shaking** - Dead code elimination
- **Lazy Loading** - Dynamic imports for routes
- **Service Worker** - Intelligent caching strategy

### Accessibility
- **WCAG 2.1 AA** - Full keyboard navigation
- **Focus Management** - Visible focus indicators
- **Screen Reader** - Semantic HTML + ARIA labels
- **Color Contrast** - 4.5:1 minimum ratio

### AI Analyst

In AI Analyst, select **Learning Guide** to see the steps for Models, Risk and Backtest. Select it again to hide the guide without leaving the current tab. In Backtest, **Play example** replays fixed sample results without running the Python engine.

### Quick Search

Open Quick Search with Ctrl+K or Command+K. Choose Projects, press Down twice and press Enter to focus the Financial Dashboard card. Up from the search field starts at the last visible result. Enter in the field selects the first result. Escape dismisses the search without opening a result.

## 📦 Quick Start

```bash
# Install dependencies
npm install

# Development server (port 5173)
npm run dev

# Production build
npm run build

# Preview production
npm run preview
```

## Learning assistant keyboard check

Open the learning assistant, type a question and choose a quick prompt. Only the prompt should appear in the chat. The draft should stay editable, even if it matches the prompt. When using an input method, confirm a candidate with Enter and check that the text stays in the field. Press Enter again or choose **Send question** to send the draft once and clear it. Also select a candidate by tapping it, pause briefly, then press Enter. The first press should send the draft.

## 🎨 Design System

### Colors (CSS Custom Properties)
- Light/Dark theme via CSS variables
- OKLCH color space for perceptual uniformity
- Glow effects with `--glow-color` token

### Typography
- **Inter Variable** - Headlines & body
- **JetBrains Mono** - Code blocks
- `text-balance` for headline wrapping

### Animations
- `fade-in`, `fade-up`, `slide-up`
- `shimmer` for loading states
- `glow` for interactive elements
- Spring easing for natural motion

## 📱 PWA Capabilities

The app can be installed on any device:

1. **Desktop Chrome/Edge**: Click install icon in address bar
2. **Mobile Safari**: Share → Add to Home Screen
3. **Android**: Banner prompt or Menu → Install

Offline features:
- All static assets cached
- Google Fonts cached for 1 year
- Curriculum progress is stored locally and updates across tabs in the same browser profile. Before changing progress in another tab, wait for the first change to appear there. Simultaneous saves can overwrite each other even for different modules.

## 🔧 Development

### Environment
- Node.js 18, 20, or 22+
- npm 9+ or pnpm 8+

### Scripts
- `npm run dev` - Start dev server
- `npm run build` - Production build
- `npm run preview` - Preview production
- `npm run lint` - ESLint fix

### File Structure
```
src/
├── components/     # UI Components
├── lib/
│   ├── constants.js   # Curriculum data
│   ├── store.js       # Zustand stores
│   ├── theme.jsx      # Theme provider
│   └── utils.js       # Utilities
├── App.jsx         # Root component
├── main.jsx        # Entry point
└── index.css       # Global styles
```

## 📄 License

Apache 2.0 - Based on JPMorgan Chase Python Training
