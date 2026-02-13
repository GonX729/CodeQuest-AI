import { motion } from 'framer-motion'

interface ProgressBarProps {
  value: number
  max?: number
  variant?: 'primary' | 'xp' | 'level' | 'streak' | 'success' | 'warning' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
  labelFormat?: 'percent' | 'value' | 'custom'
  customLabel?: string
  animated?: boolean
}

export default function ProgressBar({
  value,
  max = 100,
  variant = 'primary',
  size = 'md',
  showLabel = false,
  labelFormat = 'percent',
  customLabel,
  animated = true
}: ProgressBarProps) {
  const percentage = Math.min(Math.max((value / max) * 100, 0), 100)

  const variantClasses = {
    primary: 'bg-primary-500',
    xp: 'bg-game-xp',
    level: 'bg-game-level',
    streak: 'bg-game-streak',
    success: 'bg-green-500',
    warning: 'bg-yellow-500',
    danger: 'bg-red-500'
  }

  const sizeClasses = {
    sm: 'h-1.5',
    md: 'h-2.5',
    lg: 'h-4'
  }

  const getLabel = () => {
    if (customLabel) return customLabel
    
    switch (labelFormat) {
      case 'percent':
        return `${Math.round(percentage)}%`
      case 'value':
        return `${value} / ${max}`
      default:
        return `${Math.round(percentage)}%`
    }
  }

  return (
    <div className="w-full">
      {showLabel && (
        <div className="flex justify-between text-sm mb-1">
          <span className="text-gray-400">{getLabel()}</span>
        </div>
      )}
      <div
        className={`
          w-full bg-gray-800 rounded-full overflow-hidden
          ${sizeClasses[size]}
        `}
      >
        <motion.div
          className={`h-full rounded-full ${variantClasses[variant]}`}
          initial={animated ? { width: 0 } : false}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
        />
      </div>
    </div>
  )
}

// XP Progress with level indicator
interface XPProgressProps {
  currentXP: number
  xpToNextLevel: number
  level: number
}

export function XPProgress({ currentXP, xpToNextLevel, level }: XPProgressProps) {
  // Calculate percentage for potential future use
  const _percentage = (currentXP / xpToNextLevel) * 100
  void _percentage // Silence unused variable warning

  return (
    <div className="space-y-2">
      <div className="flex justify-between text-sm">
        <span className="text-gray-400">Level {level}</span>
        <span className="text-game-xp">{currentXP} / {xpToNextLevel} XP</span>
      </div>
      <div className="relative">
        <ProgressBar value={currentXP} max={xpToNextLevel} variant="xp" size="lg" />
        <div className="absolute -right-1 top-1/2 -translate-y-1/2 w-6 h-6 bg-gray-900 border-2 border-game-xp rounded-full flex items-center justify-center text-xs font-bold text-game-xp">
          {level + 1}
        </div>
      </div>
    </div>
  )
}

// Circular progress
interface CircularProgressProps {
  value: number
  max?: number
  size?: number
  strokeWidth?: number
  variant?: 'primary' | 'xp' | 'level' | 'streak' | 'success'
  showLabel?: boolean
  label?: string
}

export function CircularProgress({
  value,
  max = 100,
  size = 80,
  strokeWidth = 8,
  variant = 'primary',
  showLabel = true,
  label
}: CircularProgressProps) {
  const percentage = Math.min(Math.max((value / max) * 100, 0), 100)
  const radius = (size - strokeWidth) / 2
  const circumference = radius * 2 * Math.PI
  const offset = circumference - (percentage / 100) * circumference

  const variantColors = {
    primary: '#8B5CF6',
    xp: '#FFD700',
    level: '#10B981',
    streak: '#F97316',
    success: '#22C55E'
  }

  return (
    <div className="relative inline-flex items-center justify-center">
      <svg width={size} height={size} className="-rotate-90">
        {/* Background circle */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="#374151"
          strokeWidth={strokeWidth}
        />
        {/* Progress circle */}
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={variantColors[variant]}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
        />
      </svg>
      {showLabel && (
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-lg font-bold text-white">{Math.round(percentage)}%</span>
          {label && <span className="text-xs text-gray-500">{label}</span>}
        </div>
      )}
    </div>
  )
}
