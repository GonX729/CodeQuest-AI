import { motion } from 'framer-motion'

interface BadgeProps {
  variant?: 'xp' | 'level' | 'streak' | 'success' | 'warning' | 'danger' | 'info' | 'default'
  size?: 'sm' | 'md' | 'lg'
  children: React.ReactNode
  icon?: React.ReactNode
  animated?: boolean
}

export default function Badge({
  variant = 'default',
  size = 'md',
  children,
  icon,
  animated = false
}: BadgeProps) {
  const variantClasses = {
    xp: 'bg-game-xp/20 text-game-xp border-game-xp/30',
    level: 'bg-game-level/20 text-game-level border-game-level/30',
    streak: 'bg-game-streak/20 text-game-streak border-game-streak/30',
    success: 'bg-green-500/20 text-green-400 border-green-500/30',
    warning: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
    danger: 'bg-red-500/20 text-red-400 border-red-500/30',
    info: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
    default: 'bg-gray-700/50 text-gray-300 border-gray-600/50'
  }

  const sizeClasses = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-2.5 py-1 text-sm',
    lg: 'px-3 py-1.5 text-base'
  }

  const content = (
    <span
      className={`
        inline-flex items-center gap-1.5 rounded-full border font-medium
        ${variantClasses[variant]}
        ${sizeClasses[size]}
      `}
    >
      {icon && <span className="flex-shrink-0">{icon}</span>}
      {children}
    </span>
  )

  if (animated) {
    return (
      <motion.span
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        transition={{ type: 'spring', stiffness: 500, damping: 30 }}
      >
        {content}
      </motion.span>
    )
  }

  return content
}

// Preset badges for common use cases
export function XPBadge({ amount }: { amount: number }) {
  return (
    <Badge variant="xp" icon="✨">
      +{amount} XP
    </Badge>
  )
}

export function LevelBadge({ level }: { level: number }) {
  return (
    <Badge variant="level">
      Lv. {level}
    </Badge>
  )
}

export function StreakBadge({ days }: { days: number }) {
  return (
    <Badge variant="streak" icon="🔥">
      {days} day{days !== 1 ? 's' : ''}
    </Badge>
  )
}

export function DifficultyBadge({ difficulty }: { difficulty: 'easy' | 'medium' | 'hard' }) {
  const variants = {
    easy: 'success',
    medium: 'warning',
    hard: 'danger'
  } as const

  return (
    <Badge variant={variants[difficulty]}>
      {difficulty.charAt(0).toUpperCase() + difficulty.slice(1)}
    </Badge>
  )
}
