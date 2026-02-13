import { useState, useCallback, useMemo } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuthStore } from '../../stores/authStore'
import { 
  EnvelopeIcon, 
  UserIcon, 
  CheckIcon,
  XMarkIcon 
} from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'
import { cn } from '../../lib/utils'
import { ANIMATION_VARIANTS, TRANSITIONS } from '../../lib/constants'
import Button from '../../components/ui/Button'
import Card from '../../components/ui/Card/index'
import { FormField, PasswordField } from '../../components/ui/Input'
import { Divider, Stack, ProgressBar } from '../../components/ui/Layout'

// Password strength requirements
const passwordRequirements = [
  { label: 'At least 8 characters', test: (p: string) => p.length >= 8 },
  { label: 'Contains uppercase letter', test: (p: string) => /[A-Z]/.test(p) },
  { label: 'Contains lowercase letter', test: (p: string) => /[a-z]/.test(p) },
  { label: 'Contains a number', test: (p: string) => /\d/.test(p) },
]

// Social login buttons
const socialProviders = [
  {
    name: 'GitHub',
    icon: (
      <svg className="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 2C6.477 2 2 6.477 2 12c0 4.42 2.865 8.164 6.839 9.489.5.092.682-.217.682-.482 0-.237-.008-.866-.013-1.7-2.782.604-3.369-1.341-3.369-1.341-.454-1.155-1.11-1.462-1.11-1.462-.908-.62.069-.608.069-.608 1.003.07 1.531 1.03 1.531 1.03.892 1.529 2.341 1.087 2.91.831.092-.646.35-1.086.636-1.336-2.22-.253-4.555-1.11-4.555-4.943 0-1.091.39-1.984 1.029-2.683-.103-.253-.446-1.27.098-2.647 0 0 .84-.269 2.75 1.025A9.578 9.578 0 0112 6.836c.85.004 1.705.114 2.504.336 1.909-1.294 2.747-1.025 2.747-1.025.546 1.377.203 2.394.1 2.647.64.699 1.028 1.592 1.028 2.683 0 3.842-2.339 4.687-4.566 4.935.359.309.678.919.678 1.852 0 1.336-.012 2.415-.012 2.743 0 .267.18.579.688.481C19.138 20.161 22 16.418 22 12c0-5.523-4.477-10-10-10z" />
      </svg>
    ),
  },
  {
    name: 'Google',
    icon: (
      <svg className="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12.545,10.239v3.821h5.445c-0.712,2.315-2.647,3.972-5.445,3.972c-3.332,0-6.033-2.701-6.033-6.032s2.701-6.032,6.033-6.032c1.498,0,2.866,0.549,3.921,1.453l2.814-2.814C17.503,2.988,15.139,2,12.545,2C7.021,2,2.543,6.477,2.543,12s4.478,10,10.002,10c8.396,0,10.249-7.85,9.426-11.748L12.545,10.239z" />
      </svg>
    ),
  },
]

export default function RegisterPage() {
  const [email, setEmail] = useState('')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [agreedToTerms, setAgreedToTerms] = useState(false)
  const [formErrors, setFormErrors] = useState<Record<string, string>>({})
  
  const navigate = useNavigate()
  const { register, isLoading, error, clearError } = useAuthStore()

  // Calculate password strength
  const passwordStrength = useMemo(() => {
    const passed = passwordRequirements.filter(req => req.test(password)).length
    const percentage = (passed / passwordRequirements.length) * 100
    return {
      passed,
      percentage,
      label: passed === 0 ? 'Too weak' : passed <= 2 ? 'Weak' : passed === 3 ? 'Good' : 'Strong',
      variant: passed === 0 ? 'danger' : passed <= 2 ? 'warning' : passed === 3 ? 'primary' : 'success',
    }
  }, [password])

  // Validate form
  const validateForm = useCallback(() => {
    const errors: Record<string, string> = {}
    
    if (!email) {
      errors.email = 'Email is required'
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      errors.email = 'Please enter a valid email'
    }
    
    if (!username) {
      errors.username = 'Username is required'
    } else if (username.length < 3) {
      errors.username = 'Username must be at least 3 characters'
    } else if (username.length > 20) {
      errors.username = 'Username must be less than 20 characters'
    } else if (!/^[a-zA-Z0-9_]+$/.test(username)) {
      errors.username = 'Username can only contain letters, numbers, and underscores'
    }
    
    if (!password) {
      errors.password = 'Password is required'
    } else if (password.length < 8) {
      errors.password = 'Password must be at least 8 characters'
    }
    
    if (password !== confirmPassword) {
      errors.confirmPassword = 'Passwords do not match'
    }
    
    if (!agreedToTerms) {
      errors.terms = 'You must agree to the terms and conditions'
    }
    
    setFormErrors(errors)
    return Object.keys(errors).length === 0
  }, [email, username, password, confirmPassword, agreedToTerms])

  // Handle form submission
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    clearError()
    
    if (!validateForm()) return
    
    try {
      await register(email, username, password)
      toast.success('Welcome to CodeQuest AI! 🎮')
      navigate('/dashboard')
    } catch (err) {
      // Error is handled by the store
    }
  }

  // Handle social login (placeholder)
  const handleSocialLogin = (provider: string) => {
    toast.error(`${provider} login coming soon!`)
  }

  return (
    <motion.div
      initial={ANIMATION_VARIANTS.scaleIn.initial}
      animate={ANIMATION_VARIANTS.scaleIn.animate}
      transition={TRANSITIONS.smooth}
    >
      <Card variant="glass" padding="lg" className="w-full max-w-md">
        {/* Header */}
        <div className="text-center mb-8">
          <motion.div
            initial={{ scale: 0, rotate: -180 }}
            animate={{ scale: 1, rotate: 0 }}
            transition={{ type: 'spring', stiffness: 300, damping: 20 }}
            className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-primary-500 to-accent-500 mb-4"
          >
            <span className="text-3xl">🚀</span>
          </motion.div>
          <h1 className="text-2xl font-bold text-white mb-2">Create Account</h1>
          <p className="text-gray-400">Start your coding adventure</p>
        </div>

        {/* Error Alert */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="mb-6 p-4 bg-red-500/10 border border-red-500/30 rounded-lg overflow-hidden"
              role="alert"
            >
              <div className="flex items-start gap-3">
                <XMarkIcon className="w-5 h-5 text-red-400 flex-shrink-0" />
                <p className="text-red-400 text-sm flex-1">{error}</p>
                <button
                  onClick={clearError}
                  className="text-red-400 hover:text-red-300"
                  aria-label="Dismiss"
                >
                  <XMarkIcon className="w-5 h-5" />
                </button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Registration Form */}
        <form onSubmit={handleSubmit} className="space-y-5" noValidate>
          <FormField
            label="Email Address"
            name="email"
            type="email"
            placeholder="you@example.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            error={formErrors.email}
            required
            autoComplete="email"
            leftAddon={<EnvelopeIcon className="w-5 h-5" />}
          />

          <FormField
            label="Username"
            name="username"
            type="text"
            placeholder="Choose a username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            error={formErrors.username}
            helperText="3-20 characters, letters, numbers, and underscores only"
            required
            autoComplete="username"
            leftAddon={<UserIcon className="w-5 h-5" />}
          />

          <div>
            <PasswordField
              label="Password"
              name="password"
              placeholder="Create a strong password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              error={formErrors.password}
              autoComplete="new-password"
            />
            
            {/* Password Strength Indicator */}
            {password && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                className="mt-3 space-y-2"
              >
                <div className="flex items-center gap-2">
                  <ProgressBar 
                    value={passwordStrength.percentage} 
                    variant={passwordStrength.variant as any}
                    size="sm"
                  />
                  <span className={cn(
                    'text-xs font-medium whitespace-nowrap',
                    passwordStrength.variant === 'danger' && 'text-red-400',
                    passwordStrength.variant === 'warning' && 'text-yellow-400',
                    passwordStrength.variant === 'primary' && 'text-primary-400',
                    passwordStrength.variant === 'success' && 'text-green-400',
                  )}>
                    {passwordStrength.label}
                  </span>
                </div>
                
                <ul className="grid grid-cols-2 gap-1.5">
                  {passwordRequirements.map((req) => {
                    const passed = req.test(password)
                    return (
                      <li
                        key={req.label}
                        className={cn(
                          'flex items-center gap-1.5 text-xs transition-colors',
                          passed ? 'text-green-400' : 'text-gray-500'
                        )}
                      >
                        {passed ? (
                          <CheckIcon className="w-3.5 h-3.5" />
                        ) : (
                          <span className="w-3.5 h-3.5 rounded-full border border-current flex-shrink-0" />
                        )}
                        {req.label}
                      </li>
                    )
                  })}
                </ul>
              </motion.div>
            )}
          </div>

          <PasswordField
            label="Confirm Password"
            name="confirmPassword"
            placeholder="Confirm your password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            error={formErrors.confirmPassword}
            success={confirmPassword && password === confirmPassword ? 'Passwords match!' : undefined}
            autoComplete="new-password"
          />

          {/* Terms Checkbox */}
          <div className="flex items-start gap-3">
            <input
              type="checkbox"
              id="terms"
              checked={agreedToTerms}
              onChange={(e) => setAgreedToTerms(e.target.checked)}
              className={cn(
                'mt-1 w-4 h-4 rounded border-gray-600 bg-gray-800',
                'text-primary-500 focus:ring-primary-500 focus:ring-offset-gray-900',
                formErrors.terms && 'border-red-500'
              )}
            />
            <label htmlFor="terms" className="text-sm text-gray-400">
              I agree to the{' '}
              <Link to="/terms" className="text-primary-400 hover:text-primary-300">
                Terms of Service
              </Link>{' '}
              and{' '}
              <Link to="/privacy" className="text-primary-400 hover:text-primary-300">
                Privacy Policy
              </Link>
            </label>
          </div>
          {formErrors.terms && (
            <p className="text-red-400 text-xs -mt-3">{formErrors.terms}</p>
          )}

          <Button
            type="submit"
            variant="primary"
            size="lg"
            fullWidth
            isLoading={isLoading}
            loadingText="Creating account..."
            className="mt-6"
          >
            Create Account
          </Button>
        </form>

        {/* Divider */}
        <div className="my-6">
          <Divider label="Or sign up with" />
        </div>

        {/* Social Login */}
        <Stack direction="horizontal" gap="md">
          {socialProviders.map((provider) => (
            <Button
              key={provider.name}
              variant="secondary"
              fullWidth
              leftIcon={provider.icon}
              onClick={() => handleSocialLogin(provider.name)}
            >
              {provider.name}
            </Button>
          ))}
        </Stack>

        {/* Login Link */}
        <p className="mt-8 text-center text-gray-400">
          Already have an account?{' '}
          <Link
            to="/login"
            className="text-primary-400 hover:text-primary-300 font-medium transition-colors"
          >
            Sign in
          </Link>
        </p>
      </Card>
    </motion.div>
  )
}
