import { type ReactNode } from 'react'
import { motion } from 'framer-motion'
import { cn } from '../../lib/utils'
import { ANIMATION_VARIANTS, TRANSITIONS } from '../../lib/constants'

/**
 * Container - Centered content wrapper with max-width
 */
interface ContainerProps {
  /** Max width variant */
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'full'
  /** Padding on sides */
  padding?: boolean
  /** Center content */
  center?: boolean
  children: ReactNode
  className?: string
}

const containerSizes = {
  sm: 'max-w-2xl',
  md: 'max-w-4xl',
  lg: 'max-w-6xl',
  xl: 'max-w-7xl',
  full: 'max-w-full',
}

export function Container({
  size = 'xl',
  padding = true,
  center = true,
  children,
  className,
}: ContainerProps) {
  return (
    <div
      className={cn(
        containerSizes[size],
        padding && 'px-4 sm:px-6 lg:px-8',
        center && 'mx-auto',
        className
      )}
    >
      {children}
    </div>
  )
}

/**
 * Section - Page section with consistent spacing
 */
interface SectionProps {
  /** Vertical padding size */
  spacing?: 'sm' | 'md' | 'lg' | 'xl'
  /** Add top border */
  bordered?: boolean
  /** Background variant */
  bg?: 'transparent' | 'subtle' | 'muted'
  children: ReactNode
  className?: string
  id?: string
}

const sectionSpacing = {
  sm: 'py-8',
  md: 'py-12',
  lg: 'py-16',
  xl: 'py-24',
}

const sectionBg = {
  transparent: '',
  subtle: 'bg-gray-800/30',
  muted: 'bg-gray-800/50',
}

export function Section({
  spacing = 'lg',
  bordered = false,
  bg = 'transparent',
  children,
  className,
  id,
}: SectionProps) {
  return (
    <section
      id={id}
      className={cn(
        sectionSpacing[spacing],
        sectionBg[bg],
        bordered && 'border-t border-gray-800',
        className
      )}
    >
      {children}
    </section>
  )
}

/**
 * Grid - Responsive grid layout
 */
interface GridProps {
  /** Number of columns at different breakpoints */
  cols?: {
    default?: number
    sm?: number
    md?: number
    lg?: number
    xl?: number
  }
  /** Gap between items */
  gap?: 'sm' | 'md' | 'lg' | 'xl'
  children: ReactNode
  className?: string
}

const gapClasses = {
  sm: 'gap-3',
  md: 'gap-4',
  lg: 'gap-6',
  xl: 'gap-8',
}

export function Grid({ cols = { default: 1, md: 2, lg: 3 }, gap = 'md', children, className }: GridProps) {
  const colClasses = [
    cols.default && `grid-cols-${cols.default}`,
    cols.sm && `sm:grid-cols-${cols.sm}`,
    cols.md && `md:grid-cols-${cols.md}`,
    cols.lg && `lg:grid-cols-${cols.lg}`,
    cols.xl && `xl:grid-cols-${cols.xl}`,
  ].filter(Boolean).join(' ')

  return (
    <div className={cn('grid', colClasses, gapClasses[gap], className)}>
      {children}
    </div>
  )
}

/**
 * Stack - Vertical or horizontal flex layout
 */
interface StackProps {
  /** Stack direction */
  direction?: 'vertical' | 'horizontal'
  /** Alignment */
  align?: 'start' | 'center' | 'end' | 'stretch'
  /** Justify content */
  justify?: 'start' | 'center' | 'end' | 'between' | 'around'
  /** Gap between items */
  gap?: 'xs' | 'sm' | 'md' | 'lg' | 'xl'
  /** Wrap items */
  wrap?: boolean
  children: ReactNode
  className?: string
}

const stackGaps = {
  xs: 'gap-1',
  sm: 'gap-2',
  md: 'gap-4',
  lg: 'gap-6',
  xl: 'gap-8',
}

const alignClasses = {
  start: 'items-start',
  center: 'items-center',
  end: 'items-end',
  stretch: 'items-stretch',
}

const justifyClasses = {
  start: 'justify-start',
  center: 'justify-center',
  end: 'justify-end',
  between: 'justify-between',
  around: 'justify-around',
}

export function Stack({
  direction = 'vertical',
  align = 'stretch',
  justify = 'start',
  gap = 'md',
  wrap = false,
  children,
  className,
}: StackProps) {
  return (
    <div
      className={cn(
        'flex',
        direction === 'vertical' ? 'flex-col' : 'flex-row',
        alignClasses[align],
        justifyClasses[justify],
        stackGaps[gap],
        wrap && 'flex-wrap',
        className
      )}
    >
      {children}
    </div>
  )
}

/**
 * PageHeader - Consistent page header layout
 */
interface PageHeaderProps {
  /** Page title */
  title: string
  /** Page description */
  description?: string
  /** Icon or emoji */
  icon?: ReactNode
  /** Action buttons */
  actions?: ReactNode
  /** Breadcrumb or back link */
  breadcrumb?: ReactNode
  /** Animate on mount */
  animate?: boolean
  className?: string
}

export function PageHeader({
  title,
  description,
  icon,
  actions,
  breadcrumb,
  animate = true,
  className,
}: PageHeaderProps) {
  const content = (
    <div className={cn('space-y-4', className)}>
      {breadcrumb && <div className="text-sm">{breadcrumb}</div>}
      
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="flex items-center gap-3">
          {icon && (
            <span className="text-3xl flex-shrink-0" aria-hidden="true">
              {icon}
            </span>
          )}
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold text-white">{title}</h1>
            {description && (
              <p className="text-gray-400 mt-1">{description}</p>
            )}
          </div>
        </div>
        
        {actions && (
          <div className="flex items-center gap-3 flex-shrink-0">
            {actions}
          </div>
        )}
      </div>
    </div>
  )

  if (animate) {
    return (
      <motion.div
        initial={ANIMATION_VARIANTS.slideUp.initial}
        animate={ANIMATION_VARIANTS.slideUp.animate}
        transition={TRANSITIONS.smooth}
      >
        {content}
      </motion.div>
    )
  }

  return content
}

/**
 * Divider - Visual separator
 */
interface DividerProps {
  /** Orientation */
  orientation?: 'horizontal' | 'vertical'
  /** Label in the middle */
  label?: string
  className?: string
}

export function Divider({ orientation = 'horizontal', label, className }: DividerProps) {
  if (orientation === 'vertical') {
    return (
      <div
        className={cn('w-px bg-gray-700 self-stretch', className)}
        role="separator"
        aria-orientation="vertical"
      />
    )
  }

  if (label) {
    return (
      <div className={cn('relative flex items-center', className)} role="separator">
        <div className="flex-1 border-t border-gray-700" />
        <span className="px-3 text-sm text-gray-500 bg-gray-900">{label}</span>
        <div className="flex-1 border-t border-gray-700" />
      </div>
    )
  }

  return (
    <div
      className={cn('border-t border-gray-700', className)}
      role="separator"
      aria-orientation="horizontal"
    />
  )
}

/**
 * EmptyState - Placeholder for empty content
 */
interface EmptyStateProps {
  /** Icon or illustration */
  icon?: ReactNode
  /** Title */
  title: string
  /** Description */
  description?: string
  /** Action button */
  action?: ReactNode
  className?: string
}

export function EmptyState({
  icon,
  title,
  description,
  action,
  className,
}: EmptyStateProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        'flex flex-col items-center justify-center text-center py-16 px-4',
        className
      )}
    >
      {icon && (
        <div className="text-6xl mb-4 opacity-50" aria-hidden="true">
          {icon}
        </div>
      )}
      <h3 className="text-lg font-semibold text-white mb-2">{title}</h3>
      {description && (
        <p className="text-gray-400 max-w-sm mb-6">{description}</p>
      )}
      {action}
    </motion.div>
  )
}

/**
 * Badge/Chip component
 */
interface BadgeProps {
  /** Badge variant */
  variant?: 'default' | 'primary' | 'success' | 'warning' | 'danger' | 'info'
  /** Badge size */
  size?: 'sm' | 'md' | 'lg'
  /** Make it pill shaped */
  pill?: boolean
  /** Optional icon */
  icon?: ReactNode
  children: ReactNode
  className?: string
}

const badgeVariants = {
  default: 'bg-gray-700 text-gray-300',
  primary: 'bg-primary-500/20 text-primary-400',
  success: 'bg-green-500/20 text-green-400',
  warning: 'bg-yellow-500/20 text-yellow-400',
  danger: 'bg-red-500/20 text-red-400',
  info: 'bg-blue-500/20 text-blue-400',
}

const badgeSizes = {
  sm: 'px-2 py-0.5 text-xs',
  md: 'px-2.5 py-1 text-xs',
  lg: 'px-3 py-1.5 text-sm',
}

export function Badge({
  variant = 'default',
  size = 'md',
  pill = true,
  icon,
  children,
  className,
}: BadgeProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 font-medium',
        badgeVariants[variant],
        badgeSizes[size],
        pill ? 'rounded-full' : 'rounded-md',
        className
      )}
    >
      {icon && <span className="flex-shrink-0">{icon}</span>}
      {children}
    </span>
  )
}

/**
 * Avatar component
 */
interface AvatarProps {
  /** Image source */
  src?: string
  /** Alt text / name for fallback */
  name: string
  /** Size variant */
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl'
  /** Show online status */
  status?: 'online' | 'offline' | 'away' | 'busy'
  className?: string
}

const avatarSizes = {
  xs: 'w-6 h-6 text-xs',
  sm: 'w-8 h-8 text-sm',
  md: 'w-10 h-10 text-base',
  lg: 'w-12 h-12 text-lg',
  xl: 'w-16 h-16 text-xl',
}

const statusColors = {
  online: 'bg-green-500',
  offline: 'bg-gray-500',
  away: 'bg-yellow-500',
  busy: 'bg-red-500',
}

export function Avatar({ src, name, size = 'md', status, className }: AvatarProps) {
  // Get initials from name
  const initials = name
    .split(' ')
    .map(word => word[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)

  return (
    <div className={cn('relative inline-flex', className)}>
      {src ? (
        <img
          src={src}
          alt={name}
          className={cn(
            'rounded-full object-cover bg-gray-700',
            avatarSizes[size]
          )}
        />
      ) : (
        <div
          className={cn(
            'rounded-full bg-gradient-to-br from-primary-500 to-accent-500',
            'flex items-center justify-center font-bold text-white',
            avatarSizes[size]
          )}
          aria-label={name}
        >
          {initials}
        </div>
      )}
      
      {status && (
        <span
          className={cn(
            'absolute bottom-0 right-0 w-3 h-3 rounded-full border-2 border-gray-900',
            statusColors[status]
          )}
          aria-label={`Status: ${status}`}
        />
      )}
    </div>
  )
}

/**
 * ProgressBar component
 */
interface ProgressBarProps {
  /** Current value (0-100) */
  value: number
  /** Max value */
  max?: number
  /** Size variant */
  size?: 'sm' | 'md' | 'lg'
  /** Color variant */
  variant?: 'primary' | 'success' | 'warning' | 'danger' | 'xp' | 'gradient'
  /** Show label */
  showLabel?: boolean
  /** Animate on mount */
  animate?: boolean
  className?: string
}

const progressSizes = {
  sm: 'h-1.5',
  md: 'h-2.5',
  lg: 'h-4',
}

const progressColors = {
  primary: 'bg-primary-500',
  success: 'bg-green-500',
  warning: 'bg-yellow-500',
  danger: 'bg-red-500',
  xp: 'bg-game-xp',
  gradient: 'bg-gradient-to-r from-primary-500 to-accent-500',
}

export function ProgressBar({
  value,
  max = 100,
  size = 'md',
  variant = 'primary',
  showLabel = false,
  animate = true,
  className,
}: ProgressBarProps) {
  const percentage = Math.min(100, Math.max(0, (value / max) * 100))

  return (
    <div className={cn('w-full', className)}>
      <div
        className={cn(
          'w-full bg-gray-700 rounded-full overflow-hidden',
          progressSizes[size]
        )}
        role="progressbar"
        aria-valuenow={value}
        aria-valuemin={0}
        aria-valuemax={max}
      >
        <motion.div
          className={cn('h-full rounded-full', progressColors[variant])}
          initial={animate ? { width: 0 } : false}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
        />
      </div>
      
      {showLabel && (
        <div className="flex justify-between text-xs text-gray-400 mt-1">
          <span>{value.toLocaleString()}</span>
          <span>{max.toLocaleString()}</span>
        </div>
      )}
    </div>
  )
}
