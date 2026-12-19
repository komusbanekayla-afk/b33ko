import { Routes, Route, useLocation } from 'react-router-dom'
import { AnimatePresence } from 'framer-motion'
import { Home, LayoutGrid, Bell, Settings, Plus, Menu } from 'lucide-react'
import { useState, useEffect } from 'react'
import HomeScreen from './pages/HomeScreen'
import CatalogScreen from './pages/CatalogScreen'
import { BeeMascot } from './components/BeeMascot'

// B33KO Official Colors
const B33KO = {
  black: '#050505',
  ink: '#111111',
  honey: '#ffca05',
  honeyDeep: '#f2a900',
  honeySoft: '#fff0a6',
  white: '#fffefa',
  cream: '#fffaf0',
  muted: '#6d6a62',
  border: '#eee6d5',
  mint: '#baf2d2',
  blue: '#b9dcf7',
  lilac: '#e4c9f7',
  green: '#bdebd1',
  purple: '#d8b6f2',
  yellow: '#ffe36a',
}

// Top bar component
function TopBar() {
  return (
    <div className="sticky top-0 z-30 bg-b33ko-cream/90 backdrop-blur-md px-4 py-3 flex items-center justify-between border-b border-b33ko-border">
      <button className="w-9 h-9 rounded-full bg-white/60 flex items-center justify-center">
        <Menu className="w-5 h-5 text-b33ko-ink" />
      </button>
      
      <div className="flex items-center gap-2">
        <span className="text-xl font-bold text-b33ko-ink">
          B33KO
        </span>
        <div className="w-6 h-6">
          <BeeMascot size="sm" accessories={['sunglasses']} />
        </div>
      </div>
      
      <div className="flex items-center gap-2">
        <button className="w-9 h-9 rounded-full bg-white/60 flex items-center justify-center">
          <Bell className="w-5 h-5 text-b33ko-ink" />
        </button>
        <button className="w-9 h-9 rounded-full bg-white/60 flex items-center justify-center">
          <Settings className="w-5 h-5 text-b33ko-ink" />
        </button>
      </div>
    </div>
  )
}

// Bottom navigation
function BottomNav({ activeTab, onTabChange }: { 
  activeTab: 'home' | 'catalog'
  onTabChange: (tab: 'home' | 'catalog') => void
}) {
  return (
    <div className="fixed bottom-5 left-1/2 -translate-x-1/2 z-40 bg-b33ko-cream shadow-b33ko-card border border-b33ko-border rounded-full p-1.5 flex items-center gap-1">
      <button
        onClick={() => onTabChange('home')}
        className={`px-5 py-2.5 rounded-full flex items-center gap-2 transition-all ${
          activeTab === 'home'
            ? 'bg-b33ko-honey text-b33ko-black font-semibold'
            : 'text-b33ko-muted hover:text-b33ko-ink'
        }`}
      >
        <Home className="w-5 h-5" />
        <span>Home</span>
      </button>
      
      <button
        onClick={() => onTabChange('catalog')}
        className="px-5 py-2.5 rounded-full flex items-center gap-2 transition-all"
      >
        <LayoutGrid className="w-5 h-5 text-b33ko-ink" />
        <span className="text-b33ko-ink">Catalog</span>
      </button>
    </div>
  )
}

export default function App() {
  const location = useLocation()
  const [activeTab, setActiveTab] = useState<'home' | 'catalog'>('home')
  
  // Sync tab with route
  useEffect(() => {
    if (location.pathname === '/catalog') {
      setActiveTab('catalog')
    } else {
      setActiveTab('home')
    }
  }, [location.pathname])
  
  // Handle tab changes
  const handleTabChange = (tab: 'home' | 'catalog') => {
    setActiveTab(tab)
  }
  
  return (
    <div className="min-h-screen bg-b33ko-cream text-b33ko-ink relative overflow-x-hidden pb-28">
      <TopBar />
      
      <AnimatePresence mode="wait">
        <Routes>
          <Route path="/" element={<HomeScreen />} />
          <Route path="/catalog" element={<CatalogScreen />} />
        </Routes>
      </AnimatePresence>
      
      <BottomNav activeTab={activeTab} onTabChange={handleTabChange} />
    </div>
  )
}