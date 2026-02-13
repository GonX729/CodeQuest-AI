import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useAuthStore } from '../stores/authStore'
import { PlayIcon, SparklesIcon, ChevronRightIcon } from '@heroicons/react/24/outline'
import { cn } from '../lib/utils'
import { TRANSITIONS, GAME_MODES } from '../lib/constants'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card/index'
import { Container, Section, Badge, ProgressBar } from '../components/ui/Layout'

// Game modes data for feature section
const gameModes = [
  { key: 'code_maze', description: 'Navigate puzzles with logic and loops' },
  { key: 'bug_hunter', description: 'Find and fix bugs in broken code' },
  { key: 'algo_rush', description: 'Speed-solve algorithm challenges' },
  { key: 'syntax_clash', description: 'Real-time 1v1 coding battles' },
  { key: 'build_run', description: 'Complete mini-projects from scratch' },
  { key: 'ai_duel', description: 'Challenge AI opponents' },
] as const

// Stats data
const stats = [
  { value: '10K+', label: 'Active Players', icon: '👥' },
  { value: '500+', label: 'Challenges', icon: '🎯' },
  { value: '6', label: 'Game Modes', icon: '🎮' },
  { value: '24/7', label: 'AI Tutor', icon: '🤖' },
]

// AI Tutor features
const aiFeatures = [
  'Real-time code analysis',
  'Personalized hints and explanations',
  'Adaptive difficulty system',
  'Learning path recommendations',
]

// Stagger animation variants
const staggerContainer = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.1 },
  },
}

const staggerItem = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

export default function HomePage() {
  const { isAuthenticated } = useAuthStore()

  return (
    <div className="min-h-screen bg-gray-900 overflow-x-hidden">
      {/* Navigation */}
      <nav 
        className="fixed top-0 left-0 right-0 z-50 bg-gray-900/80 backdrop-blur-md border-b border-gray-800/50"
        role="navigation"
        aria-label="Main navigation"
      >
        <Container>
          <div className="flex items-center justify-between h-16">
            <Link 
              to="/" 
              className="flex items-center gap-3 group"
              aria-label="CodeQuest AI Home"
            >
              <span className="text-3xl group-hover:scale-110 transition-transform duration-300">
                🎮
              </span>
              <span className="text-xl font-bold text-white">CodeQuest AI</span>
            </Link>
            
            <div className="flex items-center gap-3">
              {isAuthenticated ? (
                <Link to="/dashboard">
                  <Button rightIcon={<ChevronRightIcon className="w-4 h-4" />}>
                    Go to Dashboard
                  </Button>
                </Link>
              ) : (
                <>
                  <Link to="/login">
                    <Button variant="ghost">Login</Button>
                  </Link>
                  <Link to="/register">
                    <Button variant="primary">Get Started</Button>
                  </Link>
                </>
              )}
            </div>
          </div>
        </Container>
      </nav>

      {/* Hero Section */}
      <Section spacing="xl" className="pt-32 pb-20">
        <Container>
          <motion.div
            className="text-center"
            initial="hidden"
            animate="show"
            variants={staggerContainer}
          >
            <motion.div variants={staggerItem}>
              <Badge variant="primary" size="lg" className="mb-6">
                <SparklesIcon className="w-4 h-4" />
                Now with AI-Powered Feedback
              </Badge>
            </motion.div>

            <motion.h1
              variants={staggerItem}
              className="text-5xl md:text-6xl lg:text-7xl font-bold text-white mb-6 leading-tight"
            >
              Learn to Code.
              <br />
              <span className="bg-gradient-to-r from-primary-400 via-accent-400 to-primary-400 bg-clip-text text-transparent">
                Play to Master.
              </span>
            </motion.h1>

            <motion.p
              variants={staggerItem}
              className="text-xl text-gray-400 max-w-2xl mx-auto mb-10 leading-relaxed"
            >
              Transform your coding journey with gamified challenges, real-time battles,
              and an AI tutor that adapts to your skill level.
            </motion.p>

            <motion.div
              variants={staggerItem}
              className="flex flex-col sm:flex-row gap-4 justify-center"
            >
              <Link to="/register">
                <Button 
                  variant="primary" 
                  size="xl"
                  leftIcon={<PlayIcon className="w-5 h-5" />}
                  className="shadow-lg shadow-primary-500/30 hover:shadow-primary-500/50"
                >
                  Start Playing Free
                </Button>
              </Link>
              <a href="#features">
                <Button variant="secondary" size="xl">
                  Learn More
                </Button>
              </a>
            </motion.div>

            {/* Stats */}
            <motion.div
              variants={staggerItem}
              className="grid grid-cols-2 md:grid-cols-4 gap-6 mt-20"
            >
              {stats.map((stat, index) => (
                <motion.div
                  key={stat.label}
                  className="text-center p-4"
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: 0.4 + index * 0.1 }}
                >
                  <span className="text-3xl mb-2 block">{stat.icon}</span>
                  <div className="text-3xl md:text-4xl font-bold bg-gradient-to-r from-primary-400 to-accent-400 bg-clip-text text-transparent">
                    {stat.value}
                  </div>
                  <div className="text-gray-500 text-sm mt-1">{stat.label}</div>
                </motion.div>
              ))}
            </motion.div>
          </motion.div>
        </Container>
      </Section>

      {/* Game Modes Section */}
      <Section id="features" spacing="xl" bg="muted">
        <Container>
          <motion.div
            className="text-center mb-16"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={TRANSITIONS.smooth}
          >
            <h2 className="text-3xl md:text-4xl lg:text-5xl font-bold text-white mb-4">
              6 Unique Game Modes
            </h2>
            <p className="text-gray-400 max-w-2xl mx-auto text-lg">
              From puzzle-solving to competitive battles, find your perfect way to learn
            </p>
          </motion.div>

          <motion.div
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
            initial="hidden"
            whileInView="show"
            viewport={{ once: true, margin: '-100px' }}
            variants={staggerContainer}
          >
            {gameModes.map((mode) => {
              const modeConfig = GAME_MODES[mode.key]
              return (
                <motion.div key={mode.key} variants={staggerItem}>
                  <Card variant="default" padding="lg" hoverable className="h-full group">
                    <div className={cn('h-1 -mx-8 -mt-8 mb-6 bg-gradient-to-r', modeConfig.color)} />
                    <span className="text-5xl mb-4 block group-hover:scale-110 transition-transform duration-300">
                      {modeConfig.icon}
                    </span>
                    <h3 className="text-xl font-bold text-white mb-2">{modeConfig.name}</h3>
                    <p className="text-gray-400">{mode.description}</p>
                  </Card>
                </motion.div>
              )
            })}
          </motion.div>
        </Container>
      </Section>

      {/* AI Tutor Section */}
      <Section spacing="xl">
        <Container>
          <div className="grid lg:grid-cols-2 gap-12 lg:gap-20 items-center">
            <motion.div
              initial={{ opacity: 0, x: -30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={TRANSITIONS.smooth}
            >
              <Badge variant="primary" size="lg" className="mb-6">
                <SparklesIcon className="w-4 h-4" />
                AI-Powered Learning
              </Badge>
              
              <h2 className="text-3xl md:text-4xl lg:text-5xl font-bold text-white mb-6">
                Your Personal
                <br />
                <span className="text-primary-400">AI Tutor</span>
              </h2>
              
              <p className="text-gray-400 text-lg mb-8 leading-relaxed">
                Get instant, personalized feedback on your code. Our AI analyzes your
                solutions, suggests improvements, and adapts challenges to your skill level.
              </p>
              
              <ul className="space-y-4" role="list">
                {aiFeatures.map((feature, index) => (
                  <motion.li
                    key={feature}
                    className="flex items-center gap-4 text-gray-300"
                    initial={{ opacity: 0, x: -20 }}
                    whileInView={{ opacity: 1, x: 0 }}
                    viewport={{ once: true }}
                    transition={{ delay: index * 0.1 }}
                  >
                    <span className="w-8 h-8 bg-primary-500/20 rounded-full flex items-center justify-center text-primary-400 flex-shrink-0">
                      <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                      </svg>
                    </span>
                    <span className="text-lg">{feature}</span>
                  </motion.li>
                ))}
              </ul>
            </motion.div>
            
            <motion.div
              initial={{ opacity: 0, x: 30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={TRANSITIONS.smooth}
            >
              <Card variant="gradient" padding="lg" className="relative overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-br from-primary-500/10 via-transparent to-accent-500/10 pointer-events-none" />
                
                <div className="relative">
                  <div className="flex items-center gap-3 mb-6">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center text-xl">
                      🤖
                    </div>
                    <div>
                      <span className="font-bold text-white block">AI Tutor</span>
                      <span className="text-xs text-gray-500">Analyzing your code...</span>
                    </div>
                    <Badge variant="success" size="sm" className="ml-auto">Online</Badge>
                  </div>
                  
                  <div className="bg-gray-900/80 rounded-lg p-4 font-mono text-sm space-y-3 border border-gray-700/50">
                    <div className="text-gray-500 text-xs mb-3">Your code looks good! Here's feedback:</div>
                    <div className="flex items-start gap-2 text-green-400">
                      <span>✓</span>
                      <span>Correct logic implementation</span>
                    </div>
                    <div className="flex items-start gap-2 text-yellow-400">
                      <span>⚡</span>
                      <span>Consider using a list comprehension for better readability</span>
                    </div>
                    <div className="flex items-start gap-2 text-primary-400">
                      <span>📚</span>
                      <span>Related concept: Python List Operations</span>
                    </div>
                  </div>
                  
                  <div className="mt-6">
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-gray-400">Understanding Progress</span>
                      <span className="text-primary-400">78%</span>
                    </div>
                    <ProgressBar value={78} variant="gradient" size="md" animate />
                  </div>
                </div>
              </Card>
            </motion.div>
          </div>
        </Container>
      </Section>

      {/* CTA Section */}
      <Section spacing="xl" className="bg-gradient-to-br from-primary-900/50 via-gray-900 to-accent-900/50">
        <Container size="md">
          <motion.div
            className="text-center"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={TRANSITIONS.smooth}
          >
            <h2 className="text-3xl md:text-4xl lg:text-5xl font-bold text-white mb-6">
              Ready to Start Your Quest?
            </h2>
            <p className="text-gray-300 text-lg mb-10 max-w-xl mx-auto">
              Join thousands of developers already leveling up their coding skills.
              Start your journey today — it's completely free.
            </p>
            <Link to="/register">
              <Button 
                variant="primary" 
                size="xl"
                className="shadow-xl shadow-primary-500/30 hover:shadow-primary-500/50"
              >
                Create Free Account
              </Button>
            </Link>
          </motion.div>
        </Container>
      </Section>

      {/* Footer */}
      <footer className="py-12 border-t border-gray-800" role="contentinfo">
        <Container>
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <Link to="/" className="flex items-center gap-3">
              <span className="text-2xl">🎮</span>
              <span className="font-bold text-white">CodeQuest AI</span>
            </Link>
            <p className="text-gray-500 text-sm">
              © {new Date().getFullYear()} CodeQuest AI. Learn. Play. Code.
            </p>
          </div>
        </Container>
      </footer>
    </div>
  )
}
