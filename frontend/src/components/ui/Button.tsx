import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from 'react'
import { motion, type HTMLMotionProps } from 'framer-motion'
import { cn } from '../../lib/utils'
import { FOCUS_RING, TRANSITIONS } from '../../lib/constants'

// Spinner component for loading state
const Spinner = ({ className }: { className?: string }) => (
  <svg
    className={cn('animate-spin', className)}
    xmlns="http://www.w3.org/2000/svg"
    fill="none"
    viewBox="0 0 24 24"
    aria-hidden="true"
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

// Button variants configuration
const variants = {
  primary: [
    'bg-primary-600 text-white',
    'hover:bg-primary-500 active:bg-primary-700',
    'shadow-lg shadow-primary-500/25 hover:shadow-primary-500/40',
  ].join(' '),
  secondary: [
    'bg-gray-700 text-white',
    'hover:bg-gray-600 active:bg-gray-800',
    'border border-gray-600',
  ].join(' '),
  accent: [
    'bg-accent-600 text-white',
    'hover:bg-accent-500 active:bg-accent-700',
    'shadow-lg shadow-accent-500/25 hover:shadow-accent-500/40',
  ].join(' '),
  ghost: [
    'bg-transparent text-gray-300',
    'hover:bg-gray-800 hover:text-white active:bg-gray-700',
  ].join(' '),
  danger: [
    'bg-red-600 text-white',
    'hover:bg-red-500 active:bg-red-700',
    'shadow-lg shadow-red-500/25',
  ].join(' '),
  success: [
    'bg-green-600 text-white',
    'hover:bg-green-500 active:bg-green-700',
    'shadow-lg shadow-green-500/25',
  ].join(' '),
  outline: [
    'bg-transparent text-primary-400 border-2 border-primary-500',
    'hover:bg-primary-500/10 active:bg-primary-500/20',
  ].join(' '),
} as const

// Button sizes
const sizes = {
  xs: 'h-7 px-2.5 text-xs gap-1.5',
  sm: 'h-8 px-3 text-sm gap-1.5',
  md: 'h-10 px-4 text-sm gap-2',
  lg: 'h-12 px-6 text-base gap-2.5',
  xl: 'h-14 px-8 text-lg gap-3',
} as const

// Icon sizes relative to button size
const iconSizes = {
  xs: 'w-3.5 h-3.5',
  sm: 'w-4 h-4',
  md: 'w-5 h-5',
  lg: 'w-5 h-5',
  xl: 'w-6 h-6',
} as const

export interface ButtonProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children' | 'onAnimationStart' | 'onAnimationEnd' | 'onDrag' | 'onDragEnd' | 'onDragStart'> {
  /** Button style variant */
  variant?: keyof typeof variants
  /** Button size */
  size?: keyof typeof sizes
  /** Full width button */
  fullWidth?: boolean
  /** Loading state */
  isLoading?: boolean
  /** Loading text (shown instead of children during loading) */
  loadingText?: string
  /** Icon on the left */
  leftIcon?: ReactNode
  /** Icon on the right */
  rightIcon?: ReactNode
  /** Disable hover animation */
  disableAnimation?: boolean
  /** Button content */
  children: ReactNode
}

/**
 * Button Component
 * 
 * A flexible button component with multiple variants, sizes, and states.
 * Supports loading states, icons, and animations.
 * 
 * @example
 * ```tsx
 * <Button variant="primary" size="lg" leftIcon={<PlayIcon />}>
 *   Start Game
 * </Button>
 * ```
 */
const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      variant = 'primary',
      size = 'md',
      fullWidth = false,
      isLoading = false,
      loadingText,
      leftIcon,
      rightIcon,
      disableAnimation = false,
      disabled,
      className,
      children,
      ...props
    },
    ref
  ) => {
    const isDisabled = disabled || isLoading

    // Motion props for animation
    const motionProps: HTMLMotionProps<'button'> = disableAnimation
      ? {}
      : {
          whileHover: isDisabled ? {} : { scale: 1.02 },
          whileTap: isDisabled ? {} : { scale: 0.98 },
          transition: TRANSITIONS.spring,
        }

    return (
      <motion.button
        ref={ref}
        disabled={isDisabled}
        className={cn(
          // Base styles
          'inline-flex items-center justify-center font-medium rounded-lg',
          'transition-colors duration-200',
          FOCUS_RING,
          
          // Variant styles
          variants[variant],
          
          // Size styles
          sizes[size],
          
          // State styles
          fullWidth && 'w-full',
          isDisabled && 'opacity-50 cursor-not-allowed pointer-events-none',
          
          // Custom classes
          className
        )}
        {...motionProps}
        {...props}
      >
        {/* Loading spinner or left icon */}
        {isLoading ? (
          <Spinner className={iconSizes[size]} />
        ) : leftIcon ? (
          <span className={cn('flex-shrink-0', iconSizes[size])}>
            {leftIcon}
          </span>
        ) : null}

        {/* Button text */}
        <span className={cn(isLoading && !loadingText && 'sr-only')}>
          {isLoading && loadingText ? loadingText : children}
        </span>

        {/* Right icon (hidden during loading) */}
        {rightIcon && !isLoading && (
          <span className={cn('flex-shrink-0', iconSizes[size])}>
            {rightIcon}
          </span>
        )}
      </motion.button>
    )
  }
)

Button.displayName = 'Button'

export default Button

// Icon Button variant for icon-only buttons
export interface IconButtonProps extends Omit<ButtonProps, 'leftIcon' | 'rightIcon' | 'children'> {
  /** Accessible label for screen readers */
  'aria-label': string
  /** Icon to display */
  icon: ReactNode
}

export const IconButton = forwardRef<HTMLButtonElement, IconButtonProps>(
  ({ icon, size = 'md', className, ...props }, ref) => {
    // Square sizing for icon buttons
    const iconButtonSizes = {
      xs: 'w-7 h-7',
      sm: 'w-8 h-8',
      md: 'w-10 h-10',
      lg: 'w-12 h-12',
      xl: 'w-14 h-14',
    } as const

    return (
      <Button
        ref={ref}
        size={size}
        className={cn(iconButtonSizes[size], 'px-0', className)}
        {...props}
      >
        <span className={iconSizes[size]}>{icon}</span>
      </Button>
    )
  }
)

IconButton.displayName = 'IconButton'

// Button Group for related actions
interface ButtonGroupProps {
  children: ReactNode
  className?: string
  /** Stack buttons vertically on mobile */
  responsive?: boolean
}

export function ButtonGroup({ children, className, responsive = false }: ButtonGroupProps) {
  return (
    <div
      className={cn(
        'inline-flex',
        responsive ? 'flex-col sm:flex-row' : 'flex-row',
        'gap-3',
        className
      )}
      role="group"
    >
      {children}
    </div>
  )
}
