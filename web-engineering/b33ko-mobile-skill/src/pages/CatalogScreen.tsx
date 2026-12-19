import { motion } from 'framer-motion'
import { ChevronRight } from 'lucide-react'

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

// Skill category data
const categories = [
  { id: 'topics', name: 'Topics', description: 'conversations, projects and context management', icon: '💬' },
  { id: 'groups', name: 'Groups Work', description: 'team collaboration, groups and shared workspaces', icon: '👥' },
  { id: 'memory', name: 'Memory', description: 'persistent contextual memory and retrieval', icon: '🧠' },
  { id: 'browser', name: 'Browser', description: 'controlled web research and browsing', icon: '🌐' },
  { id: 'ideas', name: 'Ideas & Voice', description: 'brainstorming, transcription and voice interaction', icon: '💡' },
  { id: 'computer', name: 'Computer', description: 'controlled computer-use and desktop automation', icon: '💻' },
  { id: 'reminders', name: 'Reminders', description: 'scheduled reminders and notifications', icon: '⏰' },
  { id: 'websites', name: 'Websites', description: 'website creation, editing and publishing workflows', icon: '🌐' },
  { id: 'github', name: 'GitHub', description: 'repo audit, code review, PR management', icon: '🐙' },
  { id: 'cron', name: 'Cron', description: 'scheduled checks, recurring tasks', icon: '⏱️' },
  { id: 'files', name: 'Files', description: 'document, sheet, deck creation', icon: '📁' },
  { id: 'brand', name: 'Brand Gallery', description: 'asset storage, logo management, templates', icon: '🎨' },
  { id: 'skydrive', name: 'SkyDrive', description: 'cloud storage, file sync, backup', icon: '☁️' },
  { id: 'catalog', name: 'Catalog', description: 'all 103 skills across 17 categories', icon: '📋' },
  { id: 'approvals', name: 'Approvals', description: 'pending actions, email approvals', icon: '✅' },
  { id: 'scheduler', name: 'Scheduler', description: 'scheduled tasks, cron expressions', icon: '📅' },
  { id: 'queue', name: 'Queue', description: 'pending, running, completed jobs', icon: '📦' },
]

const skillsByCategory: Record<string, string[]> = {
  topics: ['Conversations', 'Projects', 'Context', 'Thread management'],
  groups: ['Team collaboration', 'Shared workspaces', 'Group chat'],
  memory: ['Persistent memory', 'Memory search', 'Context recall'],
  browser: ['Web research', 'Summarization', 'Data extraction'],
  ideas: ['Brainstorming', 'Voice interaction', 'Creative generation'],
  computer: ['Desktop automation', 'File operations', 'Process control'],
  reminders: ['Scheduled notifications', 'Task alerts', 'Calendar integration'],
  websites: ['Website creation', 'Content editing', 'Publish workflows'],
  github: ['Repo audit', 'Code review', 'PR management'],
  cron: ['Scheduled checks', 'Recurring tasks', 'Time triggers'],
  files: ['Document creation', 'Sheets', 'Decks'],
  brand: ['Asset storage', 'Logo management', 'Template library'],
  skydrive: ['Cloud storage', 'File sync', 'Backup'],
  catalog: ['All skills', 'Skill discovery', 'Skill installation'],
  approvals: ['Pending actions', 'Email approvals', 'Approval history'],
  scheduler: ['Scheduled tasks', 'Cron editor', 'Execution history'],
  queue: ['Pending jobs', 'Running jobs', 'Job logs'],
}

export default function CatalogScreen() {
  return (
    <div className="px-4 pb-2">
      <div className="space-y-6">
        {categories.map((category) => (
          <motion.div
            key={category.id}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3 }}
          >
            {/* Category Header with 3D bee avatar */}
            <div className="flex items-center gap-3 mb-3">
              <div className="w-11 h-11 rounded-2xl bg-b33ko-white flex items-center justify-center shadow-lg border border-b33ko-border">
                <span className="text-2xl">{category.icon}</span>
              </div>
              <div>
                <h3 className="text-lg font-bold text-b33ko-ink">{category.name}</h3>
                <p className="text-xs text-b33ko-muted">{category.description}</p>
              </div>
            </div>
            
            {/* Category List Box */}
            <div className="bg-b33ko-white rounded-[30px] overflow-hidden divide-y divide-b33ko-border">
              {(skillsByCategory[category.id] || []).map((skill, index) => (
                <motion.button
                  key={skill}
                  whileTap={{ scale: 0.98 }}
                  className="w-full px-4 py-3.5 flex items-center justify-between text-left hover:bg-b33ko-cream transition-colors"
                >
                  <span className="text-[15px] font-medium text-b33ko-ink">{skill}</span>
                  <ChevronRight className="w-4 h-4 text-b33ko-muted" />
                </motion.button>
              ))}
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}