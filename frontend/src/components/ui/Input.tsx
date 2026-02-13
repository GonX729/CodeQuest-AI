import {
  forwardRef,
  useState,
  type InputHTMLAttributes,
  type TextareaHTMLAttributes,
  type ReactNode,
  useId,
} from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ExclamationCircleIcon, CheckCircleIcon } from '@heroicons/react/24/outline'
import { cn } from '../../lib/utils'
import { FOCUS_RING } from '../../lib/constants'

// Shared input styling
const inputBaseStyles = [
  'w-full px-4 py-2.5 rounded-lg',
  'bg-gray-800/50 border border-gray-700',
  'text-white placeholder-gray-500',
  'transition-all duration-200',
  FOCUS_RING,
].join(' ')

const inputVariants = {
  default: '',
  error: 'border-red-500/50 focus-visible:ring-red-500',
  success: 'border-green-500/50 focus-visible:ring-green-500',
}

const inputSizes = {
  sm: 'h-9 text-sm',
  md: 'h-11 text-base',
  lg: 'h-13 text-lg',
}

// Label component
interface LabelProps {
  htmlFor?: string
  required?: boolean
  children: ReactNode
  className?: string
}

export function Label({ htmlFor, required, children, className }: LabelProps) {
  return (
    <label
      htmlFor={htmlFor}
      className={cn(
        'block text-sm font-medium text-gray-300 mb-1.5',
        className
      )}
    >
      {children}
      {required && (
        <span className="text-red-400 ml-1" aria-hidden="true">
          *
        </span>
      )}
    </label>
  )
}

// Helper text component
interface HelperTextProps {
  variant?: 'default' | 'error' | 'success'
  children: ReactNode
  className?: string
}

export function HelperText({ variant = 'default', children, className }: HelperTextProps) {
  const variants = {
    default: 'text-gray-500',
    error: 'text-red-400',
    success: 'text-green-400',
  }

  const icons = {
    default: null,
    error: <ExclamationCircleIcon className="w-4 h-4" />,
    success: <CheckCircleIcon className="w-4 h-4" />,
  }

  return (
    <AnimatePresence mode="wait">
      <motion.p
        initial={{ opacity: 0, y: -5 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -5 }}
        className={cn(
          'flex items-center gap-1.5 text-sm mt-1.5',
          variants[variant],
          className
        )}
        role={variant === 'error' ? 'alert' : undefined}
      >
        {icons[variant]}
        {children}
      </motion.p>
    </AnimatePresence>
  )
}

// Input component
export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  /** Input size variant */
  inputSize?: keyof typeof inputSizes
  /** Validation state */
  variant?: keyof typeof inputVariants
  /** Left addon (icon or text) */
  leftAddon?: ReactNode
  /** Right addon (icon or text) */
  rightAddon?: ReactNode
  /** Full width */
  fullWidth?: boolean
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  (
    {
      inputSize = 'md',
      variant = 'default',
      leftAddon,
      rightAddon,
      fullWidth = true,
      className,
      disabled,
      ...props
    },
    ref
  ) => {
    return (
      <div className={cn('relative', fullWidth && 'w-full')}>
        {/* Left addon */}
        {leftAddon && (
          <div className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none text-gray-500">
            {leftAddon}
          </div>
        )}

        <input
          ref={ref}
          disabled={disabled}
          className={cn(
            inputBaseStyles,
            inputSizes[inputSize],
            inputVariants[variant],
            leftAddon && 'pl-10',
            rightAddon && 'pr-10',
            disabled && 'opacity-50 cursor-not-allowed',
            className
          )}
          {...props}
        />

        {/* Right addon */}
        {rightAddon && (
          <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none text-gray-500">
            {rightAddon}
          </div>
        )}
      </div>
    )
  }
)

Input.displayName = 'Input'

// Textarea component
export interface TextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  /** Validation state */
  variant?: keyof typeof inputVariants
  /** Enable auto-resize */
  autoResize?: boolean
}

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ variant = 'default', autoResize = false, className, disabled, ...props }, ref) => {
    return (
      <textarea
        ref={ref}
        disabled={disabled}
        className={cn(
          inputBaseStyles,
          'min-h-[100px] py-3',
          inputVariants[variant],
          autoResize && 'resize-none overflow-hidden',
          disabled && 'opacity-50 cursor-not-allowed',
          className
        )}
        {...props}
      />
    )
  }
)

Textarea.displayName = 'Textarea'

// FormField - combines label, input, and helper text
export interface FormFieldProps {
  /** Field label */
  label: string
  /** Field name/id */
  name: string
  /** Field type */
  type?: string
  /** Placeholder text */
  placeholder?: string
  /** Required field */
  required?: boolean
  /** Disabled state */
  disabled?: boolean
  /** Error message */
  error?: string
  /** Success message */
  success?: string
  /** Helper text */
  helperText?: string
  /** Current value */
  value?: string
  /** Change handler */
  onChange?: (e: React.ChangeEvent<HTMLInputElement>) => void
  /** Input size */
  inputSize?: keyof typeof inputSizes
  /** Left addon */
  leftAddon?: ReactNode
  /** Right addon */
  rightAddon?: ReactNode
  /** Custom class */
  className?: string
  /** Auto-complete hint */
  autoComplete?: string
}

export function FormField({
  label,
  name,
  type = 'text',
  placeholder,
  required = false,
  disabled = false,
  error,
  success,
  helperText,
  value,
  onChange,
  inputSize = 'md',
  leftAddon,
  rightAddon,
  className,
  autoComplete,
}: FormFieldProps) {
  const id = useId()
  const fieldId = `${name}-${id}`
  
  // Determine variant from validation state
  const variant = error ? 'error' : success ? 'success' : 'default'

  return (
    <div className={cn('space-y-1.5', className)}>
      <Label htmlFor={fieldId} required={required}>
        {label}
      </Label>
      
      <Input
        id={fieldId}
        name={name}
        type={type}
        placeholder={placeholder}
        required={required}
        disabled={disabled}
        value={value}
        onChange={onChange}
        inputSize={inputSize}
        variant={variant}
        leftAddon={leftAddon}
        rightAddon={rightAddon}
        autoComplete={autoComplete}
        aria-invalid={!!error}
        aria-describedby={
          error || success || helperText ? `${fieldId}-description` : undefined
        }
      />

      {/* Helper/Error/Success text */}
      {(error || success || helperText) && (
        <div id={`${fieldId}-description`}>
          {error && <HelperText variant="error">{error}</HelperText>}
          {success && !error && <HelperText variant="success">{success}</HelperText>}
          {helperText && !error && !success && (
            <HelperText variant="default">{helperText}</HelperText>
          )}
        </div>
      )}
    </div>
  )
}

// Password Input with visibility toggle
export interface PasswordInputProps extends Omit<FormFieldProps, 'type' | 'rightAddon'> {
  showPasswordToggle?: boolean
}

export function PasswordField({ showPasswordToggle = true, ...props }: PasswordInputProps) {
  const [showPassword, setShowPassword] = useState(false)

  return (
    <FormField
      {...props}
      type={showPassword ? 'text' : 'password'}
      rightAddon={
        showPasswordToggle ? (
          <button
            type="button"
            onClick={() => setShowPassword(!showPassword)}
            className="text-gray-400 hover:text-white transition-colors pointer-events-auto"
            aria-label={showPassword ? 'Hide password' : 'Show password'}
          >
            {showPassword ? (
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
              </svg>
            ) : (
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
              </svg>
            )}
          </button>
        ) : undefined
      }
    />
  )
}
