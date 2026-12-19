import { motion } from 'framer-motion'
import { MessageCircle, Users, Database, Globe, Lightbulb, Calculator, Coffee, Code } from 'lucide-react'
import { BeeMascot } from '../components/BeeMascot'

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

// Color variants for bento cards (B33KO style)
const cardColors = {
  mint: `bg-${B33KO.mint}`,
  blue: `bg-${B33KO.blue}`,
  honey: `bg-${B33KO.honey}`,
  cream: `bg-${B33KO.cream}`,
  green: `bg-${B33KO.green}`,
  lilac: `bg-${B33KO.lilac}`,
  yellow: `bg-${B33KO.yellow}`,
}

// Bento Card component
interface BentoCardProps {
  title: string
  subtitle: string
  color: keyof typeof cardColors
  mascotProp?: string
  onClick?: () => void
}

function BentoCard({ title, subtitle, color, mascotProp, onClick }: BentoCardProps) {
  return (
    <motion.div
      whileTap={{ scale: 0.98 }}
      onClick={onClick}
      className={`relative ${cardColors[color]} rounded-[30px] p-5 overflow-hidden cursor-pointer transition-transform`}
    >
      {/* Circular button top-right */}
      <button className="absolute top-3 right-3 w-9 h-9 rounded-full bg-white/60 flex items-center justify-center">
        <motion.div
          whileHover={{ rotate: 45 }}
          transition={{ duration: 0.2 }}
        >
          <svg className="w-4 h-4 text-b33ko-ink" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
          </svg>
        </motion.div>
      </button>
      
      <div className="mt-4">
        <h3 className="text-xl font-bold leading-tight text-b33ko-ink">{title}</h3>
        <p className="text-sm text-b33ko-muted mt-1 leading-snug max-w-[75%]">{subtitle}</p>
      </div>
      
      {/* Mascot anchored bottom-right */}
      <div className="absolute -bottom-2 -right-2 w-32 h-32 flex items-center justify-center pointer-events-none">
        <BeeMascot size="xs" accessories={mascotProp ? [mascotProp, 'sunglasses'] : ['sunglasses']} />
      </div>
    </motion.div>
  )
}

// Cards data
const cards = [
  { id: 'topics', title: 'Topics', subtitle: 'a chat for every task', color: 'mint' as const, mascotProp: 'chat-bubble' },
  { id: 'group', title: 'Group work', subtitle: 'add me to a chat', note: 'with a subscription', color: 'blue' as const, mascotProp: 'reaction' },
  { id: 'memory', title: 'Memory', subtitle: 'I remember everything about you', color: 'honey' as const, mascotProp: 'sticky-note' },
  { id: 'browser', title: 'Browser', subtitle: 'I visit websites', color: 'green' as const, mascotProp: 'browser' },
  { id: 'understand', title: 'I understand it all', subtitle: 'voice, photos, documents', color: 'cream' as const, mascotProp: 'microphone' },
  { id: 'computer', title: 'Computer', subtitle: 'numbers, files, formats', color: 'yellow' as const, mascotProp: 'laptop' },
  { id: 'reminders', title: 'Reminders', subtitle: 'right on time', color: 'lilac' as const, mascotProp: 'clock' },
  { id: 'websites', title: 'Websites', subtitle: 'I build and publish them', badge: '● 46 requests in 24h', color: 'honey' as const, mascotProp: 'hard-hat' },
]

export default function HomeScreen() {
  return (
    <div className="px-4 pt-2">
      <div className="grid grid-cols-2 gap-3">
        {cards.map((card, index) => (
          <motion.div
            key={card.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05 }}
          >
            <BentoCard
              title={card.title}
              subtitle={card.subtitle}
              color={card.color}
              mascotProp={card.mascotProp}
            />
            {card.note && (
              <p className="text-xs text-b33ko-muted mt-1 px-1">{card.note}</p>
            )}
          </motion.div>
        ))}
      </div>
      
      {/* Bottom feature card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="mt-3 mb-4 bg-b33ko-cream rounded-[30px] p-5 flex items-center justify-between border border-b33ko-border"
      >
        <div>
          <h3 className="font-bold text-b33ko-ink">All skills</h3>
          <p className="text-sm text-b33ko-muted">Scenarios, services and connections in the catalog</p>
        </div>
        <button className="bg-b33ko-black text-b33ko-honey px-4 py-2 rounded-full text-sm font-medium">
          Open →
        </button>
      </motion.div>
      
      {/* Bee with chef hat on the side */}
      <motion.div
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.6 }}
        className="absolute -right-8 -bottom-8 w-40 h-40 pointer-events-none"
      >
        <BeeMascot size="sm" accessories={['chef-hat', 'whisk', 'sunglasses']} />
      </motion.div>
    </div>
  )
}