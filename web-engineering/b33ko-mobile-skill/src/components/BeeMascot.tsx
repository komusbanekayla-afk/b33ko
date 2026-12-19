import { motion } from 'framer-motion'

interface BeeMascotProps {
  size?: 'xs' | 'sm' | 'md' | 'lg'
  accessories?: string[]
  className?: string
}

// Size classes
const sizeClasses = {
  xs: 'w-4 h-4',
  sm: 'w-5 h-5',
  md: 'w-6 h-6',
  lg: 'w-8 h-8',
}

export function BeeMascot({ 
  size = 'md', 
  accessories = [], 
  className = '' 
}: BeeMascotProps) {
  const sizeClass = sizeClasses[size]
  
  return (
    <motion.div 
      className={`flex items-center justify-center ${sizeClass} ${className}`}
      animate={{ y: [0, -2, 0] }}
      transition={{ duration: 2, repeat: Infinity, ease: 'easeInOut' }}
    >
      {/* Bee SVG - Matte clay style */}
      <svg viewBox="0 0 48 48" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        {/* Bee body */}
        <ellipse cx="24" cy="32" rx="16" ry="12" fill="#FFC800" stroke="#141414" strokeWidth="1.5" />
        
        {/* Black stripes */}
        <path d="M24 8 L24 32" stroke="#141414" strokeWidth="2" />
        <path d="M14 16 C18 14, 22 16, 26 18" fill="none" stroke="#141414" strokeWidth="2" />
        <path d="M26 18 C30 16, 34 18, 38 16" fill="none" stroke="#141414" strokeWidth="2" />
        <path d="M16 24 C20 22, 28 22, 32 24" fill="none" stroke="#141414" strokeWidth="2" />
        
        {/* Wings */}
        <ellipse cx="16" cy="20" rx="8" ry="6" fill="#FFFFFF" fillOpacity="0.8" />
        <ellipse cx="32" cy="20" rx="8" ry="6" fill="#FFFFFF" fillOpacity="0.8" />
        
        {/* Antennae */}
        <path d="M18 8 L16 4" stroke="#FF9F00" strokeWidth="2" />
        <circle cx="15" cy="3" r="2" fill="#FF9F00" />
        <path d="M30 8 L32 4" stroke="#FF9F00" strokeWidth="2" />
        <circle cx="33" cy="3" r="2" fill="#FF9F00" />
        
        {/* Sunglasses - glossy black */}
        {accessories.includes('sunglasses') && (
          <>
            <rect x="18" y="24" width="8" height="4" rx="2" fill="#000" />
            <rect x="22" y="23" width="4" height="2" fill="#333" />
            <rect x="26" y="23" width="4" height="2" fill="#333" />
            <rect x="22" y="25" width="4" height="2" fill="#333" />
            <rect x="26" y="25" width="4" height="2" fill="#333" />
          </>
        )}
        
        {/* Chef hat */}
        {accessories.includes('chef-hat') && (
          <>
            <ellipse cx="24" cy="6" rx="10" ry="4" fill="white" stroke="#141414" strokeWidth="1" />
            <path d="M14 6 L34 6" stroke="#141414" strokeWidth="1" />
            <path d="M14 9 L34 9" stroke="#FFB6C1" strokeWidth="0.5" />
            <rect x="18" y="9" width="12" height="3" rx="1" fill="#FFC800" />
          </>
        )}
        
        {/* Whisk - chef accessory */}
        {accessories.includes('whisk') && (
          <path d="M34 12 C36 14, 38 16, 40 14" fill="none" stroke="#FFC800" strokeWidth="1.5" />
        )}
        
        {/* Chat bubble */}
        {accessories.includes('chat-bubble') && (
          <>
            <path d="M30 20 L38 18 L38 28 L30 30 Z" fill="#FFFFFF" stroke="#9CA8FF" strokeWidth="1" />
            <circle cx="33" cy="23" r="1.5" fill="#9CA8FF" />
          </>
        )}
        
        {/* Reaction bubbles */}
        {accessories.includes('reaction') && (
          <>
            <circle cx="12" cy="8" r="3" fill="#FFC800" />
            <path d="M11 8 L13 10 L15 8" fill="none" stroke="#141414" strokeWidth="1.5" strokeLinecap="round" />
            <circle cx="8" cy="15" r="2" fill="red" />
            <circle cx="12" cy="15" r="2" fill="red" />
            <circle cx="16" cy="15" r="2" fill="red" />
          </>
        )}
        
        {/* Sticky notes */}
        {accessories.includes('sticky-note') && (
          <>
            <rect x="8" y="32" width="8" height="6" rx="1" fill="#FFC800" stroke="#141414" strokeWidth="0.5" />
            <path d="M10 34 L14 34" stroke="#141414" strokeWidth="0.5" />
            <rect x="44" y="18" width="10" height="7" rx="1" fill="#FFB6C1" stroke="#141414" strokeWidth="0.5" />
          </>
        )}
        
        {/* Browser window */}
        {accessories.includes('browser') && (
          <>
            <rect x="10" y="16" width="20" height="12" rx="2" fill="white" stroke="#141414" strokeWidth="1" />
            <circle cx="15" cy="20" r="2" fill="#9CA8FF" />
            <rect x="19" y="22" width="8" height="2" fill="#9CA8FF" />
            <path d="M27 22 L29 22" stroke="#141414" strokeWidth="1" />
            <circle cx="31" cy="22" r="1" fill="none" stroke="#141414" strokeWidth="1" />
            <circle cx="20" cy="18" r="3" fill="none" stroke="#FFC800" strokeWidth="1.5" />
            <path d="M17 18 L23 18" stroke="#FFC800" strokeWidth="1" />
            <path d="M20 15 L20 21" stroke="#FFC800" strokeWidth="1" />
          </>
        )}
        
        {/* Laptop */}
        {accessories.includes('laptop') && (
          <>
            <rect x="10" y="24" width="20" height="10" rx="2" fill="#141414" opacity="0.1" stroke="#141414" strokeWidth="1" />
            <rect x="12" y="26" width="16" height="6" rx="1" fill="#141414" opacity="0.3" />
            <rect x="34" y="24" width="8" height="6" rx="1" fill="#FFC800" stroke="#141414" strokeWidth="0.5" />
            <rect x="36" y="26" width="4" height="2" fill="#141414" />
            <rect x="40" y="26" width="4" height="2" fill="#141414" />
          </>
        )}
        
        {/* Alarm clock */}
        {accessories.includes('clock') && (
          <>
            <rect x="14" y="22" width="8" height="12" rx="2" fill="#FF9F00" stroke="#141414" strokeWidth="1" />
            <rect x="16" y="24" width="4" height="8" rx="1" fill="#141414" />
            <line x1="18" y1="27" x2="18" y2="25" stroke="#FFC800" strokeWidth="1.5" />
            <circle cx="18" cy="30" r="1.5" fill="#141414" />
          </>
        )}
        
        {/* Hard hat */}
        {accessories.includes('hard-hat') && (
          <>
            <path d="M12 12 L22 8 L32 12 L32 18 L12 18 Z" fill="#FFC800" stroke="#141414" strokeWidth="1" />
            <path d="M12 18 L14 14 L22 16 L32 14 L34 18 Z" fill="#FF9F00" />
          </>
        )}
        
        {/* Microphone */}
        {accessories.includes('microphone') && (
          <>
            <rect x="22" y="5" width="4" height="12" rx="2" fill="#141414" opacity="0.2" stroke="#141414" strokeWidth="1" />
            <circle cx="24" cy="3" r="3" fill="#141414" />
            <line x1="24" y1="17" x2="24" y2="22" stroke="#141414" strokeWidth="2" />
            <rect x="20" y="22" width="8" height="2" fill="#141414" />
          </>
        )}
        
        {/* Gloves */}
        {accessories.includes('gloves') && (
          <>
            <rect x="10" y="34" width="6" height="8" rx="1" fill="#141414" />
            <rect x="32" y="34" width="6" height="8" rx="1" fill="#141414" />
          </>
        )}
        
        {/* Document icon */}
        {accessories.includes('document') && (
          <>
            <rect x="30" y="14" width="10" height="8" rx="1" fill="#FFFFFF" stroke="#141414" strokeWidth="1" />
            <path d="M34 16 L40 16" stroke="#141414" strokeWidth="1.5" />
            <rect x="34" y="18" width="6" height="4" fill="#FFC800" />
            <rect x="34" y="19" width="6" height="2" fill="#141414" />
          </>
        )}
      </svg>
    </motion.div>
  )
}