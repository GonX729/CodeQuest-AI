import { useEffect } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useGameStore } from '../stores/gameStore'
import {
  ClockIcon,
  UserGroupIcon,
  SparklesIcon,
  CheckCircleIcon,
  XMarkIcon,
  PlayIcon,
  ChevronRightIcon,
} from '@heroicons/react/24/outline'
import { cn } from '../lib/utils'
import { TRANSITIONS } from '../lib/constants'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card/index'
import { 
  Badge, 
  Stack,
} from '../components/ui/Layout'
import { GameModeCardSkeleton } from '../components/ui/Skeleton'

// Game mode configurations with detailed info
const gameModeDetails = {
  code_maze: {
    icon: '🧩',
    name: 'Code Maze',
    tagline: 'Logic meets creativity',
    description: 'Navigate through puzzles using code to control your path. Perfect for learning loops and logical thinking.',
    difficulty: 'Easy - Hard',
    avgTime: '5-15 min',
    features: ['Visual puzzles', 'Progressive difficulty', 'Multiple solutions'],
    color: 'from-blue-500 to-cyan-500',
    bgColor: 'bg-blue-500/10',
    borderColor: 'border-blue-500/30',
    textColor: 'text-blue-400',
    stats: { players: '12.5K', challenges: 150, avgRating: 4.8 },
  },
  bug_hunter: {
    icon: '🐛',
    name: 'Bug Hunter',
    tagline: 'Debug like a pro',
    description: 'Find and fix bugs in broken code. Sharpen your debugging skills and attention to detail.',
    difficulty: 'Easy - Expert',
    avgTime: '10-20 min',
    features: ['Real-world bugs', 'Partial credit', 'Hint system'],
    color: 'from-red-500 to-orange-500',
    bgColor: 'bg-red-500/10',
    borderColor: 'border-red-500/30',
    textColor: 'text-red-400',
    stats: { players: '8.2K', challenges: 200, avgRating: 4.7 },
  },
  algo_rush: {
    icon: '⚡',
    name: 'Algo Rush',
    tagline: 'Speed is everything',
    description: 'Race against time to solve algorithm challenges. Speed and accuracy both matter!',
    difficulty: 'Easy - Expert',
    avgTime: '5-10 min',
    features: ['Combo multipliers', 'Time bonuses', 'Leaderboards'],
    color: 'from-yellow-500 to-amber-500',
    bgColor: 'bg-yellow-500/10',
    borderColor: 'border-yellow-500/30',
    textColor: 'text-yellow-400',
    stats: { players: '15.1K', challenges: 120, avgRating: 4.9 },
  },
  syntax_clash: {
    icon: '⚔️',
    name: 'Syntax Clash',
    tagline: 'Real-time PvP battles',
    description: 'Real-time 1v1 PvP battles. Race other coders to solve the same challenge first!',
    difficulty: 'Varies by opponent',
    avgTime: '10-15 min',
    features: ['Live matchmaking', 'ELO rating', 'Best of 3'],
    color: 'from-purple-500 to-pink-500',
    bgColor: 'bg-purple-500/10',
    borderColor: 'border-purple-500/30',
    textColor: 'text-purple-400',
    stats: { players: '6.8K', challenges: 80, avgRating: 4.6 },
    isPvP: true,
  },
  build_run: {
    icon: '🏗️',
    name: 'Build & Run',
    tagline: 'Create from scratch',
    description: 'Complete multi-phase coding projects from scratch. Test your planning and implementation skills.',
    difficulty: 'Medium - Expert',
    avgTime: '30-60 min',
    features: ['Real projects', 'Code review', 'Performance scoring'],
    color: 'from-green-500 to-emerald-500',
    bgColor: 'bg-green-500/10',
    borderColor: 'border-green-500/30',
    textColor: 'text-green-400',
    stats: { players: '4.3K', challenges: 50, avgRating: 4.8 },
  },
  ai_duel: {
    icon: '🤖',
    name: 'AI Duel',
    tagline: 'Challenge the machine',
    description: 'Challenge AI opponents of varying difficulty. Perfect for practice without pressure.',
    difficulty: 'Novice - Master',
    avgTime: '10-20 min',
    features: ['5 AI levels', 'Learn from AI', 'Adjustable difficulty'],
    color: 'from-indigo-500 to-violet-500',
    bgColor: 'bg-indigo-500/10',
    borderColor: 'border-indigo-500/30',
    textColor: 'text-indigo-400',
    stats: { players: '9.7K', challenges: 100, avgRating: 4.7 },
  },
  code_breaker: {
    icon: '🔐',
    name: 'Code Breaker',
    tagline: 'Crack the cipher',
    description: 'Decrypt messages and solve cryptographic puzzles using algorithms and pattern recognition.',
    difficulty: 'Easy - Expert',
    avgTime: '10-20 min',
    features: ['Multiple ciphers', 'Pattern analysis', 'Decryption tools'],
    color: 'from-slate-500 to-zinc-600',
    bgColor: 'bg-slate-500/10',
    borderColor: 'border-slate-500/30',
    textColor: 'text-slate-400',
    stats: { players: '5.2K', challenges: 80, avgRating: 4.6 },
  },
  data_quest: {
    icon: '📊',
    name: 'Data Quest',
    tagline: 'Master the database',
    description: 'Write SQL queries and manipulate data to extract insights. Essential for backend developers.',
    difficulty: 'Easy - Expert',
    avgTime: '15-30 min',
    features: ['Real databases', 'Query optimization', 'Multiple dialects'],
    color: 'from-teal-500 to-cyan-500',
    bgColor: 'bg-teal-500/10',
    borderColor: 'border-teal-500/30',
    textColor: 'text-teal-400',
    stats: { players: '7.8K', challenges: 120, avgRating: 4.8 },
  },
  pattern_master: {
    icon: '🎯',
    name: 'Pattern Master',
    tagline: 'Regex wizardry',
    description: 'Craft regular expressions to match, extract, and transform text. Master the power of patterns.',
    difficulty: 'Easy - Expert',
    avgTime: '10-20 min',
    features: ['Interactive tester', 'Pattern library', 'Efficiency scoring'],
    color: 'from-rose-500 to-pink-500',
    bgColor: 'bg-rose-500/10',
    borderColor: 'border-rose-500/30',
    textColor: 'text-rose-400',
    stats: { players: '4.5K', challenges: 90, avgRating: 4.5 },
  },
  code_golf: {
    icon: '🏃',
    name: 'Code Golf',
    tagline: 'Less is more',
    description: 'Write the shortest possible code that solves the problem. Every character counts!',
    difficulty: 'Medium - Expert',
    avgTime: '15-30 min',
    features: ['Character counting', 'Global leaderboard', 'Multiple languages'],
    color: 'from-lime-500 to-green-500',
    bgColor: 'bg-lime-500/10',
    borderColor: 'border-lime-500/30',
    textColor: 'text-lime-400',
    stats: { players: '3.2K', challenges: 60, avgRating: 4.9 },
  },
  refactor_pro: {
    icon: '🔄',
    name: 'Refactor Pro',
    tagline: 'Clean code champion',
    description: 'Transform messy, complex code into clean, efficient solutions. Learn best practices.',
    difficulty: 'Medium - Expert',
    avgTime: '20-40 min',
    features: ['Quality metrics', 'Before/after', 'Design patterns'],
    color: 'from-orange-500 to-amber-500',
    bgColor: 'bg-orange-500/10',
    borderColor: 'border-orange-500/30',
    textColor: 'text-orange-400',
    stats: { players: '6.1K', challenges: 70, avgRating: 4.7 },
  },
  arcade_mode: {
    icon: '🎮',
    name: 'Arcade Mode',
    tagline: 'Quick fire coding',
    description: 'Fast-paced mini-games for quick practice. Perfect for daily warm-ups and short breaks.',
    difficulty: 'Easy - Hard',
    avgTime: '5-10 min',
    features: ['Lives system', 'Combo streaks', 'High scores'],
    color: 'from-fuchsia-500 to-purple-500',
    bgColor: 'bg-fuchsia-500/10',
    borderColor: 'border-fuchsia-500/30',
    textColor: 'text-fuchsia-400',
    stats: { players: '11.3K', challenges: 200, avgRating: 4.8 },
  },
  team_battle: {
    icon: '👥',
    name: 'Team Battle',
    tagline: 'Stronger together',
    description: 'Join forces with teammates to conquer coding challenges. Collaborate, divide, and conquer!',
    difficulty: 'Medium - Expert',
    avgTime: '30-45 min',
    features: ['Role assignment', 'Team chat', 'Code merging'],
    color: 'from-sky-500 to-blue-500',
    bgColor: 'bg-sky-500/10',
    borderColor: 'border-sky-500/30',
    textColor: 'text-sky-400',
    stats: { players: '2.8K', challenges: 40, avgRating: 4.6 },
    isMultiplayer: true,
  },
  code_review: {
    icon: '📝',
    name: 'Code Review',
    tagline: 'Eagle-eyed reviewer',
    description: 'Review code and spot bugs, security issues, and bad practices. Essential senior dev skill.',
    difficulty: 'Easy - Expert',
    avgTime: '15-25 min',
    features: ['Real scenarios', 'Severity scoring', 'Explanation mode'],
    color: 'from-emerald-500 to-teal-500',
    bgColor: 'bg-emerald-500/10',
    borderColor: 'border-emerald-500/30',
    textColor: 'text-emerald-400',
    stats: { players: '5.9K', challenges: 100, avgRating: 4.7 },
  },
  code_prediction: {
    icon: '🔮',
    name: 'Code Prediction',
    tagline: 'Mental execution',
    description: 'Read code and predict its output without running it. Test your deep understanding.',
    difficulty: 'Easy - Hard',
    avgTime: '10-15 min',
    features: ['Streak bonuses', 'Step-by-step', 'Tricky cases'],
    color: 'from-violet-500 to-indigo-500',
    bgColor: 'bg-violet-500/10',
    borderColor: 'border-violet-500/30',
    textColor: 'text-violet-400',
    stats: { players: '8.4K', challenges: 150, avgRating: 4.8 },
  },
}

type GameModeId = keyof typeof gameModeDetails

const difficulties = [
  { id: 'easy', label: 'Easy', description: 'Great for beginners', xp: 50, bgColor: 'bg-green-500/20', color: 'text-green-400' },
  { id: 'medium', label: 'Medium', description: 'Moderate challenge', xp: 100, bgColor: 'bg-yellow-500/20', color: 'text-yellow-400' },
  { id: 'hard', label: 'Hard', description: 'For experienced coders', xp: 200, bgColor: 'bg-red-500/20', color: 'text-red-400' },
]

// Animation variants
const containerVariants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.08 },
  },
}

const cardVariants = {
  hidden: { opacity: 0, y: 30, scale: 0.95 },
  show: { 
    opacity: 1, 
    y: 0, 
    scale: 1,
    transition: { type: 'spring', stiffness: 300, damping: 24 }
  },
}

export default function GameModesPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const selectedMode = searchParams.get('mode') as GameModeId | null
  const { fetchGameModes, isLoading } = useGameStore()

  useEffect(() => {
    fetchGameModes()
  }, [fetchGameModes])

  const handleModeSelect = (modeId: string) => {
    if (selectedMode === modeId) {
      setSearchParams({})
    } else {
      setSearchParams({ mode: modeId })
    }
  }

  const closeDetails = () => setSearchParams({})

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div 
        className="text-center max-w-3xl mx-auto"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={TRANSITIONS.spring}
      >
        <Badge variant="primary" className="mb-4">
          <SparklesIcon className="w-4 h-4" />
          15 Unique Game Modes
        </Badge>
        <h1 className="text-4xl lg:text-5xl font-bold text-white mb-4">
          Choose Your <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary-400 to-accent-400">Adventure</span>
        </h1>
        <p className="text-gray-400 text-lg">
          From brain-bending puzzles to real-time PvP battles – find the perfect way to level up your coding skills.
        </p>
      </motion.div>

      {/* Game Mode Grid */}
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="show"
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
      >
        {isLoading ? (
          Array.from({ length: 15 }).map((_, i) => (
            <GameModeCardSkeleton key={i} />
          ))
        ) : (
          Object.entries(gameModeDetails).map(([id, mode]) => (
            <motion.div key={id} variants={cardVariants}>
              <Card
                variant="default"
                padding="none"
                hoverable
                clickable
                className={cn(
                  'h-full group overflow-hidden transition-all duration-300',
                  selectedMode === id && 'ring-2 ring-primary-500 shadow-lg shadow-primary-500/20'
                )}
                onClick={() => handleModeSelect(id)}
              >
                {/* Gradient header */}
                <div className={cn('h-2 bg-gradient-to-r', mode.color)} />
                
                <div className="p-6">
                  {/* Icon and title */}
                  <div className="flex items-start justify-between mb-4">
                    <motion.span 
                      className="text-5xl block"
                      whileHover={{ scale: 1.1, rotate: [0, -10, 10, 0] }}
                      transition={{ duration: 0.4 }}
                    >
                      {mode.icon}
                    </motion.span>
                    <div className="flex gap-1">
                      {(mode as any).isPvP && (
                        <Badge variant="warning" size="sm">
                          <UserGroupIcon className="w-3 h-3" />
                          PvP
                        </Badge>
                      )}
                      {(mode as any).isMultiplayer && (
                        <Badge variant="success" size="sm">
                          <UserGroupIcon className="w-3 h-3" />
                          Team
                        </Badge>
                      )}
                    </div>
                  </div>
                  
                  <h3 className="text-xl font-bold text-white mb-1 group-hover:text-primary-400 transition-colors">
                    {mode.name}
                  </h3>
                  <p className={cn('text-sm font-medium mb-3', mode.textColor)}>
                    {mode.tagline}
                  </p>
                  <p className="text-gray-400 text-sm mb-4 line-clamp-2">
                    {mode.description}
                  </p>
                  
                  {/* Features */}
                  <Stack direction="horizontal" gap="xs" className="flex-wrap mb-4">
                    {mode.features.map((feature, i) => (
                      <Badge key={i} variant="default" size="sm">
                        {feature}
                      </Badge>
                    ))}
                  </Stack>
                  
                  {/* Stats */}
                  <div className="flex items-center gap-4 text-xs text-gray-500">
                    <div className="flex items-center gap-1">
                      <SparklesIcon className="w-4 h-4" />
                      {mode.difficulty}
                    </div>
                    <div className="flex items-center gap-1">
                      <ClockIcon className="w-4 h-4" />
                      {mode.avgTime}
                    </div>
                  </div>
                </div>
                
                {/* Footer */}
                <div className="px-6 pb-6">
                  <Button 
                    variant={selectedMode === id ? 'primary' : 'secondary'}
                    fullWidth
                    rightIcon={<ChevronRightIcon className="w-4 h-4" />}
                  >
                    {selectedMode === id ? 'Selected' : 'Select Mode'}
                  </Button>
                </div>
              </Card>
            </motion.div>
          ))
        )}
      </motion.div>

      {/* Selected Mode Details */}
      <AnimatePresence mode="wait">
        {selectedMode && gameModeDetails[selectedMode] && (
          <motion.div
            key={selectedMode}
            initial={{ opacity: 0, y: 40, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.98 }}
            transition={TRANSITIONS.spring}
          >
            <Card 
              variant="elevated" 
              padding="lg"
              className={cn(
                'relative overflow-hidden border',
                gameModeDetails[selectedMode].borderColor
              )}
            >
              {/* Close button */}
              <button
                onClick={closeDetails}
                className="absolute top-4 right-4 p-2 rounded-lg bg-gray-800/50 hover:bg-gray-700 transition-colors z-10"
              >
                <XMarkIcon className="w-5 h-5 text-gray-400" />
              </button>
              
              {/* Decorative gradient */}
              <div className={cn(
                'absolute top-0 right-0 w-96 h-96 rounded-full blur-3xl opacity-20 pointer-events-none bg-gradient-to-br',
                gameModeDetails[selectedMode].color
              )} />
              
              <div className="relative flex flex-col lg:flex-row gap-8">
                {/* Mode Info */}
                <div className="flex-1">
                  <div className="flex items-center gap-4 mb-6">
                    <motion.span 
                      className="text-7xl"
                      initial={{ scale: 0 }}
                      animate={{ scale: 1, rotate: [0, 10, -10, 0] }}
                      transition={{ duration: 0.5 }}
                    >
                      {gameModeDetails[selectedMode].icon}
                    </motion.span>
                    <div>
                      <h2 className="text-3xl font-bold text-white mb-1">
                        {gameModeDetails[selectedMode].name}
                      </h2>
                      <p className={cn('font-medium', gameModeDetails[selectedMode].textColor)}>
                        {gameModeDetails[selectedMode].tagline}
                      </p>
                    </div>
                  </div>
                  
                  <p className="text-gray-300 text-lg mb-6">
                    {gameModeDetails[selectedMode].description}
                  </p>
                  
                  {/* Stats Grid */}
                  <div className="grid grid-cols-3 gap-4 mb-6">
                    <Card variant="default" padding="sm" className={gameModeDetails[selectedMode].bgColor}>
                      <p className="text-2xl font-bold text-white">
                        {gameModeDetails[selectedMode].stats.players}
                      </p>
                      <p className="text-sm text-gray-400">Active Players</p>
                    </Card>
                    <Card variant="default" padding="sm" className={gameModeDetails[selectedMode].bgColor}>
                      <p className="text-2xl font-bold text-white">
                        {gameModeDetails[selectedMode].stats.challenges}+
                      </p>
                      <p className="text-sm text-gray-400">Challenges</p>
                    </Card>
                    <Card variant="default" padding="sm" className={gameModeDetails[selectedMode].bgColor}>
                      <p className="text-2xl font-bold text-white">
                        ⭐ {gameModeDetails[selectedMode].stats.avgRating}
                      </p>
                      <p className="text-sm text-gray-400">Avg Rating</p>
                    </Card>
                  </div>
                  
                  {/* Features */}
                  <h4 className="font-bold text-white mb-3">What you'll practice</h4>
                  <ul className="space-y-2">
                    {gameModeDetails[selectedMode].features.map((feature, i) => (
                      <motion.li 
                        key={i} 
                        className="flex items-center gap-3 text-gray-300"
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: i * 0.1 }}
                      >
                        <CheckCircleIcon className={cn('w-5 h-5', gameModeDetails[selectedMode].textColor)} />
                        {feature}
                      </motion.li>
                    ))}
                  </ul>
                </div>
                
                {/* Difficulty Selection */}
                <div className="lg:w-96">
                  <h4 className="font-bold text-white mb-4">Select Difficulty</h4>
                  
                  <div className="space-y-3">
                    {difficulties.map((difficulty, index) => (
                      <motion.div
                        key={difficulty.id}
                        initial={{ opacity: 0, x: 20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: index * 0.1 }}
                      >
                        <Link
                          to={`/challenge/new?mode=${selectedMode}&difficulty=${difficulty.id}`}
                        >
                          <Card 
                            variant="default" 
                            padding="md" 
                            hoverable
                            clickable
                            className="group bg-gray-900/50 hover:bg-gray-800/80"
                          >
                            <div className="flex items-center justify-between">
                              <div className="flex items-center gap-3">
                                <span className={cn(
                                  'w-10 h-10 rounded-lg flex items-center justify-center text-lg font-bold',
                                  difficulty.bgColor
                                )}>
                                  <span className={difficulty.color}>
                                    {difficulty.label.charAt(0)}
                                  </span>
                                </span>
                                <div>
                                  <Badge 
                                    variant={
                                      difficulty.id === 'easy' ? 'success' :
                                      difficulty.id === 'medium' ? 'warning' : 'danger'
                                    }
                                    className="mb-1"
                                  >
                                    {difficulty.label}
                                  </Badge>
                                  <p className="text-gray-400 text-sm">
                                    {difficulty.description}
                                  </p>
                                </div>
                              </div>
                              <Badge variant="primary" className="group-hover:bg-primary-500 group-hover:text-white">
                                +{difficulty.xp} XP
                              </Badge>
                            </div>
                          </Card>
                        </Link>
                      </motion.div>
                    ))}
                  </div>
                  
                  {/* PvP Notice */}
                  {(gameModeDetails[selectedMode] as any).isPvP && (
                    <motion.div 
                      className={cn(
                        'mt-6 p-4 rounded-xl border',
                        gameModeDetails[selectedMode].bgColor,
                        gameModeDetails[selectedMode].borderColor
                      )}
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      transition={{ delay: 0.3 }}
                    >
                      <div className="flex items-center gap-3 mb-2">
                        <UserGroupIcon className={cn('w-5 h-5', gameModeDetails[selectedMode].textColor)} />
                        <span className={cn('font-medium', gameModeDetails[selectedMode].textColor)}>
                          PvP Mode
                        </span>
                      </div>
                      <p className="text-sm text-gray-400">
                        Matchmaking will find an opponent near your skill level. Get ready for real-time competition!
                      </p>
                    </motion.div>
                  )}
                  
                  {/* Quick Start Button */}
                  <div className="mt-6">
                    <Link to={`/challenge/new?mode=${selectedMode}&difficulty=medium`}>
                      <Button
                        variant="primary"
                        size="lg"
                        fullWidth
                        leftIcon={<PlayIcon className="w-5 h-5" />}
                      >
                        Quick Start (Medium)
                      </Button>
                    </Link>
                  </div>
                </div>
              </div>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Tips Section */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
      >
        <Card 
          variant="gradient" 
          padding="lg"
          className="bg-gradient-to-r from-primary-900/30 via-gray-800/30 to-accent-900/30"
        >
          <div className="flex items-start gap-4">
            <span className="text-4xl">💡</span>
            <div>
              <h4 className="font-bold text-white text-lg mb-2">Pro Tip</h4>
              <p className="text-gray-300">
                New to CodeQuest? Start with <strong className="text-blue-400">Code Maze</strong> or{' '}
                <strong className="text-red-400">Bug Hunter</strong> to build fundamentals.
                Once comfortable, try <strong className="text-yellow-400">Algo Rush</strong> to test your speed,
                or jump into <strong className="text-purple-400">Syntax Clash</strong> for competitive fun!
              </p>
            </div>
          </div>
        </Card>
      </motion.div>
    </div>
  )
}
