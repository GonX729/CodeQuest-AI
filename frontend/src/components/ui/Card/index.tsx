import { forwardRef, type HTMLAttributes, type ReactNode } from 'react'
import { motion, type HTMLMotionProps } from 'framer-motion'
import { cn } from '../../../lib/utils'
import { ANIMATION_VARIANTS, TRANSITIONS } from '../../../lib/constants'

// Card variants
const cardVariants = {
  default: 'bg-gray-800/80 border-gray-700/50',
  elevated: 'bg-gray-800 shadow-xl shadow-black/20',
  bordered: 'bg-transparent border-2 border-gray-700',
  gradient: 'bg-gradient-to-br from-gray-800 via-gray-800/95 to-gray-900 border-gray-700/50',
  glass: 'bg-gray-800/40 backdrop-blur-xl border-gray-700/30',
  glow: 'bg-gray-800/80 border-primary-500/30 shadow-lg shadow-primary-500/10',
}

const cardPadding = {
  none: '',
  sm: 'p-4',
  md: 'p-6',
  lg: 'p-8',
}

const cardRounding = {
  none: 'rounded-none',
  sm: 'rounded-lg',
  md: 'rounded-xl',
  lg: 'rounded-2xl',
  full: 'rounded-3xl',
}

export interface CardProps extends Omit<HTMLMotionProps<'div'>, 'children'> {
  /** Card style variant */
  variant?: keyof typeof cardVariants
  /** Padding size */
  padding?: keyof typeof cardPadding
  /** Border radius */
  rounded?: keyof typeof cardRounding
  /** Enable hover effects */
  hoverable?: boolean
  /** Make card clickable (adds cursor pointer) */
  clickable?: boolean
  /** Animate on mount */
  animate?: boolean
  /** Custom glow color (tailwind class) */
  glowColor?: string
  /** Card content */
  children: ReactNode
}

/**
 * Card Component
 * 
 * A versatile card container with multiple style variants and animation support.
 * 
 * @example
 * ```tsx
 * <Card variant="glass" hoverable padding="lg">
 *   Card content
 * </Card>
 * ```
 */
const Card = forwardRef<HTMLDivElement, CardProps>(
  (
    {
      variant = 'default',
      padding = 'md',
      rounded = 'md',
      hoverable = false,
      clickable = false,
      animate = false,
      glowColor,
      className,
      children,
      ...props
    },
    ref
  ) => {
    // Hover animation props
    const hoverProps = hoverable
      ? {
          whileHover: {
            y: -4,
            transition: TRANSITIONS.smooth,
          },
        }
      : {}

    // Tap animation for clickable cards
    const tapProps = clickable
      ? {
          whileTap: { scale: 0.98 },
        }
      : {}

    // Mount animation
    const animateProps = animate
      ? {
          initial: ANIMATION_VARIANTS.slideUp.initial,
          animate: ANIMATION_VARIANTS.slideUp.animate,
          transition: TRANSITIONS.smooth,
        }
      : {}

    return (
      <motion.div
        ref={ref}
        className={cn(
          // Base styles
          'border backdrop-blur-sm',
          
          // Variant styles
          cardVariants[variant],
          cardPadding[padding],
          cardRounding[rounded],
          
          // Interactive styles
          hoverable && 'transition-all duration-300 hover:border-primary-500/50 hover:shadow-lg hover:shadow-primary-500/10',
          clickable && 'cursor-pointer',
          
          // Custom glow
          glowColor && `shadow-lg ${glowColor}`,
          
          className
        )}
        {...hoverProps}
        {...tapProps}
        {...animateProps}
        {...props}
      >
        {children}
      </motion.div>
    )
  }
)

Card.displayName = 'Card'

export default Card

// Card Header
interface CardHeaderProps extends HTMLAttributes<HTMLDivElement> {
  /** Add bottom border */
  bordered?: boolean
  children: ReactNode
}

export function CardHeader({ bordered = true, className, children, ...props }: CardHeaderProps) {
  return (
    <div
      className={cn(
        '-mx-6 -mt-6 px-6 py-4 mb-6',
        bordered && 'border-b border-gray-700/50',
        className
      )}
      {...props}
    >
      {children}
    </div>
  )
}

// Card Title
interface CardTitleProps extends HTMLAttributes<HTMLDivElement> {
  /** Icon or emoji */
  icon?: ReactNode
  /** Subtitle text */
  subtitle?: string
  /** Action element (button, link, etc) */
  action?: ReactNode
  children: ReactNode
}

export function CardTitle({ icon, subtitle, action, className, children, ...props }: CardTitleProps) {
  return (
    <div className={cn('flex items-start justify-between gap-4', className)} {...props}>
      <div className="flex items-center gap-3">
        {icon && (
          <span className="flex-shrink-0 text-2xl" aria-hidden="true">
            {icon}
          </span>
        )}
        <div>
          <h3 className="text-lg font-bold text-white">{children}</h3>
          {subtitle && <p className="text-sm text-gray-400 mt-0.5">{subtitle}</p>}
        </div>
      </div>
      {action && <div className="flex-shrink-0">{action}</div>}
    </div>
  )
}

// Card Body
interface CardBodyProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode
}

export function CardBody({ className, children, ...props }: CardBodyProps) {
  return (
    <div className={cn('', className)} {...props}>
      {children}
    </div>
  )
}

// Card Footer
interface CardFooterProps extends HTMLAttributes<HTMLDivElement> {
  /** Add top border */
  bordered?: boolean
  /** Align content */
  align?: 'left' | 'center' | 'right' | 'between'
  children: ReactNode
}

export function CardFooter({ bordered = true, align = 'right', className, children, ...props }: CardFooterProps) {
  const alignClasses = {
    left: 'justify-start',
    center: 'justify-center',
    right: 'justify-end',
    between: 'justify-between',
  }

  return (
    <div
      className={cn(
        '-mx-6 -mb-6 px-6 py-4 mt-6 flex items-center gap-3',
        bordered && 'border-t border-gray-700/50',
        alignClasses[align],
        className
      )}
      {...props}
    >
      {children}
    </div>
  )
}

// Stat Card - for displaying metrics
interface StatCardProps {
  /** Stat title */
  title: string
  /** Stat value */
  value: string | number
  /** Optional icon */
  icon?: ReactNode
  /** Change indicator */
  change?: {
    value: number
    type: 'increase' | 'decrease' | 'neutral'
  }
  /** Border accent color */
  accentColor?: 'primary' | 'xp' | 'level' | 'streak' | 'success' | 'danger'
  /** Size variant */
  size?: 'sm' | 'md' | 'lg'
}

export function StatCard({
  title,
  value,
  icon,
  change,
  accentColor = 'primary',
  size = 'md',
}: StatCardProps) {
  const accentColors = {
    primary: 'border-l-primary-500',
    xp: 'border-l-game-xp',
    level: 'border-l-game-level',
    streak: 'border-l-game-streak',
    success: 'border-l-green-500',
    danger: 'border-l-red-500',
  }

  const sizes = {
    sm: { padding: 'p-3', value: 'text-xl', title: 'text-xs' },
    md: { padding: 'p-4', value: 'text-2xl', title: 'text-sm' },
    lg: { padding: 'p-6', value: 'text-3xl', title: 'text-base' },
  }

  const changeColors = {
    increase: 'text-green-400',
    decrease: 'text-red-400',
    neutral: 'text-gray-400',
  }

  const changeIcons = {
    increase: '↑',
    decrease: '↓',
    neutral: '→',
  }

  return (
    <Card
      variant="default"
      padding="none"
      className={cn('border-l-4', accentColors[accentColor])}
    >
      <div className={cn('flex items-center gap-3', sizes[size].padding)}>
        {icon && (
          <div className="flex-shrink-0 p-2 bg-gray-900/50 rounded-lg">
            {icon}
          </div>
        )}
        <div className="flex-1 min-w-0">
          <p className={cn('text-gray-400', sizes[size].title)}>{title}</p>
          <div className="flex items-baseline gap-2">
            <p className={cn('font-bold text-white', sizes[size].value)}>
              {typeof value === 'number' ? value.toLocaleString() : value}
            </p>
            {change && (
              <span className={cn('text-sm font-medium', changeColors[change.type])}>
                {changeIcons[change.type]} {Math.abs(change.value)}
              </span>
            )}
          </div>
        </div>
      </div>
    </Card>
  )
}

// Game Mode Card
interface GameModeCardProps {
  /** Mode icon (emoji) */
  icon: string
  /** Mode name */
  name: string
  /** Mode description */
  description: string
  /** Gradient colors (from-x to-y) */
  gradient: string
  /** Features list */
  features?: string[]
  /** Difficulty range */
  difficulty?: string
  /** Average time */
  avgTime?: string
  /** Click handler */
  onClick?: () => void
  /** Is selected */
  selected?: boolean
}

export function GameModeCard({
  icon,
  name,
  description,
  gradient,
  features,
  difficulty,
  avgTime,
  onClick,
  selected = false,
}: GameModeCardProps) {
  return (
    <Card
      variant="default"
      padding="none"
      hoverable
      clickable
      onClick={onClick}
      className={cn(
        'overflow-hidden group',
        selected && 'ring-2 ring-primary-500 border-primary-500/50'
      )}
    >
      {/* Gradient header */}
      <div className={cn('h-2 bg-gradient-to-r', gradient)} />
      
      <div className="p-6">
        <span className="text-5xl mb-4 block group-hover:scale-110 transition-transform duration-300">
          {icon}
        </span>
        <h3 className="text-xl font-bold text-white mb-2">{name}</h3>
        <p className="text-gray-400 text-sm mb-4 line-clamp-2">{description}</p>
        
        {features && features.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-4">
            {features.map((feature, i) => (
              <span
                key={i}
                className="px-2 py-1 text-xs font-medium bg-primary-500/10 text-primary-400 rounded-full"
              >
                {feature}
              </span>
            ))}
          </div>
        )}
        
        {(difficulty || avgTime) && (
          <div className="flex items-center gap-4 text-sm text-gray-500">
            {difficulty && (
              <span className="flex items-center gap-1">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                {difficulty}
              </span>
            )}
            {avgTime && (
              <span className="flex items-center gap-1">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                {avgTime}
              </span>
            )}
          </div>
        )}
      </div>
    </Card>
  )
}
