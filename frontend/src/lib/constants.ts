/**
 * Design System Constants
 * Central source of truth for spacing, colors, transitions, and other design tokens
 */

// Spacing scale (in Tailwind units)
export const SPACING = {
  xs: 1,    // 0.25rem
  sm: 2,    // 0.5rem
  md: 4,    // 1rem
  lg: 6,    // 1.5rem
  xl: 8,    // 2rem
  '2xl': 12, // 3rem
  '3xl': 16, // 4rem
} as const

// Animation durations
export const DURATION = {
  instant: 0,
  fast: 150,
  normal: 200,
  slow: 300,
  slower: 500,
} as const

// Transition presets
export const TRANSITIONS = {
  default: { duration: 0.2, ease: 'easeOut' },
  smooth: { duration: 0.3, ease: [0.4, 0, 0.2, 1] },
  spring: { type: 'spring', stiffness: 300, damping: 30 },
  bounce: { type: 'spring', stiffness: 400, damping: 10 },
} as const

// Animation variants for Framer Motion
export const ANIMATION_VARIANTS = {
  fadeIn: {
    initial: { opacity: 0 },
    animate: { opacity: 1 },
    exit: { opacity: 0 },
  },
  slideUp: {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
    exit: { opacity: 0, y: -20 },
  },
  slideDown: {
    initial: { opacity: 0, y: -20 },
    animate: { opacity: 1, y: 0 },
    exit: { opacity: 0, y: 20 },
  },
  scaleIn: {
    initial: { opacity: 0, scale: 0.95 },
    animate: { opacity: 1, scale: 1 },
    exit: { opacity: 0, scale: 0.95 },
  },
  staggerContainer: {
    initial: {},
    animate: {
      transition: {
        staggerChildren: 0.1,
      },
    },
  },
  staggerItem: {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
  },
} as const

// Game mode configuration
export const GAME_MODES = {
  code_maze: {
    icon: '🧩',
    name: 'Code Maze',
    color: 'from-blue-500 to-cyan-500',
    bgColor: 'bg-blue-500/10',
    textColor: 'text-blue-400',
  },
  bug_hunter: {
    icon: '🐛',
    name: 'Bug Hunter',
    color: 'from-red-500 to-orange-500',
    bgColor: 'bg-red-500/10',
    textColor: 'text-red-400',
  },
  algo_rush: {
    icon: '⚡',
    name: 'Algo Rush',
    color: 'from-yellow-500 to-amber-500',
    bgColor: 'bg-yellow-500/10',
    textColor: 'text-yellow-400',
  },
  syntax_clash: {
    icon: '⚔️',
    name: 'Syntax Clash',
    color: 'from-purple-500 to-pink-500',
    bgColor: 'bg-purple-500/10',
    textColor: 'text-purple-400',
  },
  build_run: {
    icon: '🏗️',
    name: 'Build & Run',
    color: 'from-green-500 to-emerald-500',
    bgColor: 'bg-green-500/10',
    textColor: 'text-green-400',
  },
  ai_duel: {
    icon: '🤖',
    name: 'AI Duel',
    color: 'from-indigo-500 to-violet-500',
    bgColor: 'bg-indigo-500/10',
    textColor: 'text-indigo-400',
  },
} as const

// Difficulty configuration
export const DIFFICULTY = {
  beginner: { label: 'Beginner', color: 'bg-green-500/20 text-green-400' },
  easy: { label: 'Easy', color: 'bg-green-500/20 text-green-400' },
  medium: { label: 'Medium', color: 'bg-yellow-500/20 text-yellow-400' },
  hard: { label: 'Hard', color: 'bg-red-500/20 text-red-400' },
  expert: { label: 'Expert', color: 'bg-purple-500/20 text-purple-400' },
} as const

// Badge rarities
export const BADGE_RARITY = {
  common: { label: 'Common', gradient: 'from-gray-500 to-gray-600', glow: 'shadow-gray-500/20' },
  uncommon: { label: 'Uncommon', gradient: 'from-green-500 to-green-600', glow: 'shadow-green-500/20' },
  rare: { label: 'Rare', gradient: 'from-blue-500 to-blue-600', glow: 'shadow-blue-500/30' },
  epic: { label: 'Epic', gradient: 'from-purple-500 to-purple-600', glow: 'shadow-purple-500/40' },
  legendary: { label: 'Legendary', gradient: 'from-yellow-500 to-orange-500', glow: 'shadow-yellow-500/50' },
} as const

// Breakpoints (matching Tailwind defaults)
export const BREAKPOINTS = {
  sm: 640,
  md: 768,
  lg: 1024,
  xl: 1280,
  '2xl': 1536,
} as const

// Z-index scale
export const Z_INDEX = {
  dropdown: 10,
  sticky: 20,
  modal: 40,
  overlay: 50,
  tooltip: 60,
  toast: 70,
} as const

// Focus ring styles
export const FOCUS_RING = 'focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2 focus-visible:ring-offset-gray-900'

// Keyboard codes
export const KEYS = {
  ENTER: 'Enter',
  ESCAPE: 'Escape',
  SPACE: ' ',
  TAB: 'Tab',
  ARROW_UP: 'ArrowUp',
  ARROW_DOWN: 'ArrowDown',
  ARROW_LEFT: 'ArrowLeft',
  ARROW_RIGHT: 'ArrowRight',
} as const
