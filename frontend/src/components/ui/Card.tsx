import { forwardRef } from 'react'
import { motion, HTMLMotionProps } from 'framer-motion'

interface CardProps extends HTMLMotionProps<'div'> {
  variant?: 'default' | 'elevated' | 'bordered' | 'gradient'
  padding?: 'none' | 'sm' | 'md' | 'lg'
  hover?: boolean
  children: React.ReactNode
}

const Card = forwardRef<HTMLDivElement, CardProps>(
  ({ 
    variant = 'default', 
    padding = 'md', 
    hover = false, 
    children,
    className = '',
    ...props 
  }, ref) => {
    const variantClasses = {
      default: 'bg-gray-900/70 border border-gray-800',
      elevated: 'bg-gray-900 shadow-xl',
      bordered: 'bg-transparent border-2 border-gray-700',
      gradient: 'bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 border border-gray-700'
    }

    const paddingClasses = {
      none: 'p-0',
      sm: 'p-4',
      md: 'p-6',
      lg: 'p-8'
    }

    const hoverClasses = hover
      ? 'transition-all duration-200 hover:border-primary-500/50 hover:shadow-lg hover:shadow-primary-500/10 cursor-pointer'
      : ''

    return (
      <motion.div
        ref={ref}
        className={`
          rounded-xl backdrop-blur-sm
          ${variantClasses[variant]}
          ${paddingClasses[padding]}
          ${hoverClasses}
          ${className}
        `}
        {...props}
      >
        {children}
      </motion.div>
    )
  }
)

Card.displayName = 'Card'

export default Card

// Card subcomponents
interface CardHeaderProps {
  children: React.ReactNode
  className?: string
}

export function CardHeader({ children, className = '' }: CardHeaderProps) {
  return (
    <div className={`border-b border-gray-800 -mx-6 -mt-6 px-6 py-4 mb-6 ${className}`}>
      {children}
    </div>
  )
}

interface CardTitleProps {
  children: React.ReactNode
  subtitle?: string
  icon?: React.ReactNode
  className?: string
}

export function CardTitle({ children, subtitle, icon, className = '' }: CardTitleProps) {
  return (
    <div className={`flex items-center gap-3 ${className}`}>
      {icon && <span className="text-2xl">{icon}</span>}
      <div>
        <h3 className="text-lg font-bold text-white">{children}</h3>
        {subtitle && <p className="text-sm text-gray-400">{subtitle}</p>}
      </div>
    </div>
  )
}

interface CardFooterProps {
  children: React.ReactNode
  className?: string
}

export function CardFooter({ children, className = '' }: CardFooterProps) {
  return (
    <div className={`border-t border-gray-800 -mx-6 -mb-6 px-6 py-4 mt-6 ${className}`}>
      {children}
    </div>
  )
}

// Stat Card - commonly used for displaying metrics
interface StatCardProps {
  title: string
  value: string | number
  icon?: React.ReactNode
  change?: { value: number; type: 'increase' | 'decrease' }
  variant?: 'default' | 'xp' | 'level' | 'streak'
}

export function StatCard({ title, value, icon, change, variant = 'default' }: StatCardProps) {
  const borderColors = {
    default: 'border-l-primary-500',
    xp: 'border-l-game-xp',
    level: 'border-l-game-level',
    streak: 'border-l-game-streak'
  }

  const iconBgColors = {
    default: 'bg-primary-500/20',
    xp: 'bg-game-xp/20',
    level: 'bg-game-level/20',
    streak: 'bg-game-streak/20'
  }

  return (
    <Card className={`border-l-4 ${borderColors[variant]}`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-400 mb-1">{title}</p>
          <p className="text-2xl font-bold text-white">{value}</p>
          {change && (
            <p className={`text-sm mt-1 ${change.type === 'increase' ? 'text-green-400' : 'text-red-400'}`}>
              {change.type === 'increase' ? '↑' : '↓'} {Math.abs(change.value)}%
            </p>
          )}
        </div>
        {icon && (
          <div className={`p-3 rounded-lg ${iconBgColors[variant]}`}>
            {icon}
          </div>
        )}
      </div>
    </Card>
  )
}

// Game Mode Card
interface GameModeCardProps {
  icon: string
  title: string
  description: string
  difficulty: 'easy' | 'medium' | 'hard'
  players?: string
  onClick?: () => void
}

export function GameModeCard({ 
  icon, 
  title, 
  description, 
  difficulty, 
  players,
  onClick 
}: GameModeCardProps) {
  const difficultyColors = {
    easy: 'text-green-400',
    medium: 'text-yellow-400',
    hard: 'text-red-400'
  }

  return (
    <Card 
      hover 
      onClick={onClick}
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
    >
      <div className="flex items-start gap-4">
        <span className="text-4xl">{icon}</span>
        <div className="flex-1">
          <h3 className="font-bold text-white mb-1">{title}</h3>
          <p className="text-sm text-gray-400 mb-3">{description}</p>
          <div className="flex items-center gap-3 text-sm">
            <span className={difficultyColors[difficulty]}>
              {difficulty.charAt(0).toUpperCase() + difficulty.slice(1)}
            </span>
            {players && (
              <span className="text-gray-500">• {players}</span>
            )}
          </div>
        </div>
      </div>
    </Card>
  )
}
