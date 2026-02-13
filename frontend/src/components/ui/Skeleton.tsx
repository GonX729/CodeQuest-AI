import { type HTMLAttributes } from 'react'
import { motion } from 'framer-motion'
import { cn } from '../../lib/utils'

// Skeleton base animation
const skeletonAnimation = {
  animate: {
    opacity: [0.4, 0.7, 0.4],
  },
  transition: {
    duration: 1.5,
    repeat: Infinity,
    ease: 'easeInOut',
  },
}

// Base Skeleton Props - omit conflicting properties between React and Framer Motion
interface SkeletonProps extends Omit<HTMLAttributes<HTMLDivElement>, 'onAnimationStart' | 'onAnimationEnd' | 'onDrag' | 'onDragEnd' | 'onDragStart'> {
  /** Width (can be tailwind class or CSS value) */
  width?: string
  /** Height (can be tailwind class or CSS value) */
  height?: string
  /** Border radius variant */
  rounded?: 'none' | 'sm' | 'md' | 'lg' | 'full'
}

const roundedClasses = {
  none: 'rounded-none',
  sm: 'rounded',
  md: 'rounded-md',
  lg: 'rounded-lg',
  full: 'rounded-full',
}

/**
 * Base Skeleton component
 * Use for creating custom skeleton layouts
 */
export function Skeleton({
  width,
  height,
  rounded = 'md',
  className,
  style,
  ...props
}: SkeletonProps) {
  return (
    <motion.div
      className={cn(
        'bg-gray-700/50',
        roundedClasses[rounded],
        className
      )}
      style={{
        width: width || '100%',
        height: height || '1rem',
        ...style,
      }}
      {...skeletonAnimation}
      {...props}
    />
  )
}

/**
 * Text skeleton - mimics text lines
 */
interface TextSkeletonProps {
  /** Number of lines */
  lines?: number
  /** Last line width (percentage) */
  lastLineWidth?: string
  /** Gap between lines */
  gap?: 'sm' | 'md' | 'lg'
  className?: string
}

export function TextSkeleton({
  lines = 3,
  lastLineWidth = '60%',
  gap = 'md',
  className,
}: TextSkeletonProps) {
  const gapClasses = {
    sm: 'space-y-2',
    md: 'space-y-3',
    lg: 'space-y-4',
  }

  return (
    <div className={cn(gapClasses[gap], className)}>
      {Array.from({ length: lines }).map((_, i) => (
        <Skeleton
          key={i}
          height="0.875rem"
          width={i === lines - 1 ? lastLineWidth : '100%'}
        />
      ))}
    </div>
  )
}

/**
 * Avatar skeleton
 */
interface AvatarSkeletonProps {
  size?: 'sm' | 'md' | 'lg' | 'xl'
  className?: string
}

export function AvatarSkeleton({ size = 'md', className }: AvatarSkeletonProps) {
  const sizes = {
    sm: 'w-8 h-8',
    md: 'w-10 h-10',
    lg: 'w-12 h-12',
    xl: 'w-16 h-16',
  }

  return <Skeleton className={cn(sizes[size], className)} rounded="full" />
}

/**
 * Card skeleton - full card placeholder
 */
interface CardSkeletonProps {
  /** Show header section */
  hasHeader?: boolean
  /** Show avatar in header */
  hasAvatar?: boolean
  /** Number of content lines */
  lines?: number
  /** Show footer section */
  hasFooter?: boolean
  className?: string
}

export function CardSkeleton({
  hasHeader = true,
  hasAvatar = false,
  lines = 3,
  hasFooter = false,
  className,
}: CardSkeletonProps) {
  return (
    <div
      className={cn(
        'bg-gray-800/80 border border-gray-700/50 rounded-xl p-6',
        className
      )}
    >
      {hasHeader && (
        <div className="flex items-center gap-3 mb-4">
          {hasAvatar && <AvatarSkeleton />}
          <div className="flex-1 space-y-2">
            <Skeleton height="1.25rem" width="40%" />
            <Skeleton height="0.75rem" width="60%" />
          </div>
        </div>
      )}

      <TextSkeleton lines={lines} />

      {hasFooter && (
        <div className="flex justify-end gap-3 mt-6 pt-4 border-t border-gray-700/50">
          <Skeleton height="2.5rem" width="5rem" rounded="lg" />
          <Skeleton height="2.5rem" width="5rem" rounded="lg" />
        </div>
      )}
    </div>
  )
}

/**
 * Stat card skeleton
 */
export function StatCardSkeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        'bg-gray-800/80 border border-gray-700/50 border-l-4 border-l-gray-600 rounded-xl p-4',
        className
      )}
    >
      <div className="flex items-center gap-3">
        <Skeleton className="w-10 h-10" rounded="lg" />
        <div className="flex-1 space-y-2">
          <Skeleton height="0.75rem" width="50%" />
          <Skeleton height="1.5rem" width="70%" />
        </div>
      </div>
    </div>
  )
}

/**
 * Game mode card skeleton
 */
export function GameModeCardSkeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        'bg-gray-800/80 border border-gray-700/50 rounded-xl overflow-hidden',
        className
      )}
    >
      <Skeleton height="0.5rem" rounded="none" />
      <div className="p-6 space-y-4">
        <Skeleton className="w-12 h-12" rounded="lg" />
        <Skeleton height="1.5rem" width="60%" />
        <TextSkeleton lines={2} />
        <div className="flex gap-2">
          <Skeleton height="1.5rem" width="4rem" rounded="full" />
          <Skeleton height="1.5rem" width="4rem" rounded="full" />
        </div>
      </div>
    </div>
  )
}

/**
 * Table row skeleton
 */
interface TableRowSkeletonProps {
  columns?: number
  className?: string
}

export function TableRowSkeleton({ columns = 4, className }: TableRowSkeletonProps) {
  return (
    <div className={cn('flex items-center gap-4 p-4', className)}>
      {Array.from({ length: columns }).map((_, i) => (
        <Skeleton
          key={i}
          height="1rem"
          width={i === 0 ? '2rem' : i === 1 ? '40%' : '20%'}
          className="flex-shrink-0"
        />
      ))}
    </div>
  )
}

/**
 * Leaderboard skeleton
 */
export function LeaderboardSkeleton({ rows = 5 }: { rows?: number }) {
  return (
    <div className="bg-gray-800/80 border border-gray-700/50 rounded-xl overflow-hidden">
      {/* Header */}
      <div className="flex items-center gap-4 p-4 border-b border-gray-700/50">
        <Skeleton height="1rem" width="3rem" />
        <Skeleton height="1rem" width="40%" />
        <Skeleton height="1rem" width="20%" className="ml-auto" />
      </div>
      
      {/* Rows */}
      {Array.from({ length: rows }).map((_, i) => (
        <div
          key={i}
          className="flex items-center gap-4 p-4 border-b border-gray-700/50 last:border-b-0"
        >
          <Skeleton className="w-8 h-8" rounded="full" />
          <AvatarSkeleton size="sm" />
          <div className="flex-1 space-y-1.5">
            <Skeleton height="1rem" width="30%" />
            <Skeleton height="0.75rem" width="20%" />
          </div>
          <Skeleton height="1.5rem" width="4rem" rounded="full" />
        </div>
      ))}
    </div>
  )
}

/**
 * Challenge card skeleton
 */
export function ChallengeCardSkeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        'bg-gray-800/80 border border-gray-700/50 rounded-xl p-4',
        className
      )}
    >
      <div className="flex items-start justify-between gap-4 mb-3">
        <div className="flex-1 space-y-2">
          <Skeleton height="1.25rem" width="70%" />
          <Skeleton height="0.875rem" width="40%" />
        </div>
        <Skeleton height="1.5rem" width="4rem" rounded="full" />
      </div>
      <TextSkeleton lines={2} gap="sm" />
      <div className="flex items-center gap-2 mt-4">
        <Skeleton height="1.5rem" width="3rem" rounded="full" />
        <Skeleton height="1.5rem" width="5rem" rounded="full" />
      </div>
    </div>
  )
}

/**
 * Full page loading skeleton
 */
export function PageSkeleton() {
  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="space-y-2">
          <Skeleton height="2rem" width="12rem" />
          <Skeleton height="1rem" width="20rem" />
        </div>
        <Skeleton height="2.5rem" width="8rem" rounded="lg" />
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <StatCardSkeleton key={i} />
        ))}
      </div>

      {/* Content grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <CardSkeleton lines={4} hasFooter />
        <CardSkeleton hasHeader hasAvatar lines={3} />
        <CardSkeleton lines={5} />
      </div>
    </div>
  )
}

/**
 * Inline loading dots
 */
export function LoadingDots({ className }: { className?: string }) {
  return (
    <span className={cn('inline-flex gap-1', className)}>
      {[0, 1, 2].map((i) => (
        <motion.span
          key={i}
          className="w-1.5 h-1.5 bg-current rounded-full"
          animate={{ y: [0, -4, 0] }}
          transition={{
            duration: 0.6,
            repeat: Infinity,
            delay: i * 0.1,
          }}
        />
      ))}
    </span>
  )
}

/**
 * Spinner component
 */
interface SpinnerProps {
  size?: 'sm' | 'md' | 'lg'
  className?: string
}

export function Spinner({ size = 'md', className }: SpinnerProps) {
  const sizes = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
  }

  return (
    <svg
      className={cn('animate-spin text-primary-500', sizes[size], className)}
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
      aria-label="Loading"
    >
      <circle
        className="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        strokeWidth="4"
      />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
      />
    </svg>
  )
}

/**
 * Loading screen with centered spinner
 */
interface LoadingScreenProps {
  message?: string
  className?: string
}

export function LoadingScreen({ message = 'Loading...', className }: LoadingScreenProps) {
  return (
    <div
      className={cn(
        'flex flex-col items-center justify-center min-h-[400px] gap-4',
        className
      )}
      role="status"
      aria-label={message}
    >
      <Spinner size="lg" />
      <p className="text-gray-400 animate-pulse">{message}</p>
    </div>
  )
}
