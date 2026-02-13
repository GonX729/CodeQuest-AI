import { useEffect, useMemo } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useAuthStore } from '../stores/authStore'
import { useGameStore } from '../stores/gameStore'
import {
  PlayIcon,
  TrophyIcon,
  FireIcon,
  ClockIcon,
  ChartBarIcon,
  ArrowRightIcon,
  SparklesIcon,
} from '@heroicons/react/24/outline'
import { cn, formatNumber } from '../lib/utils'
import { GAME_MODES } from '../lib/constants'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card/index'
import { 
  Badge, 
  ProgressBar, 
  Avatar, 
  Stack,
} from '../components/ui/Layout'
import { 
  PageSkeleton 
} from '../components/ui/Skeleton'

// Quick play game modes
const quickPlayModes = [
  { key: 'code_maze', description: 'Logic puzzles' },
  { key: 'bug_hunter', description: 'Find bugs' },
  { key: 'algo_rush', description: 'Speed coding' },
  { key: 'syntax_clash', description: '1v1 PvP' },
] as const

// Mock recent challenges data
const recentChallenges = [
  { id: '1', title: 'Two Sum', difficulty: 'easy', completed: true, xp: 50 },
  { id: '2', title: 'Binary Search', difficulty: 'medium', completed: true, xp: 100 },
  { id: '3', title: 'Merge Sort', difficulty: 'hard', completed: false, xp: 200 },
  { id: '4', title: 'Graph Traversal', difficulty: 'medium', completed: false, xp: 150 },
]

// Mock badges data
const recentBadges = [
  { icon: '🎯', name: 'First Blood', earned: true },
  { icon: '⚡', name: 'Speed Demon', earned: true },
  { icon: '🔥', name: '7 Day Streak', earned: true },
  { icon: '🏆', name: 'Top 100', earned: false },
  { icon: '💡', name: 'Bug Squasher', earned: true },
  { icon: '🎮', name: 'Game Master', earned: false },
]

// Mock leaderboard data
const leaderboardData = [
  { rank: 1, name: 'CodeMaster', xp: 15420, level: 25 },
  { rank: 2, name: 'AlgoKing', xp: 14890, level: 24 },
  { rank: 3, name: 'BugSlayer', xp: 13200, level: 22 },
  { rank: 5, name: 'DevNinja', xp: 11500, level: 20 },
]

// Stagger animation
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

export default function DashboardPage() {
  const { user } = useAuthStore()
  const { fetchGameModes, isLoading } = useGameStore()

  useEffect(() => {
    fetchGameModes()
  }, [fetchGameModes])

  const profile = user?.profile

  // Calculate XP progress
  const xpProgress = useMemo(() => {
    const currentXP = profile?.xp || 0
    const xpInCurrentLevel = currentXP % 1000
    const xpNeeded = 1000
    const percentage = (xpInCurrentLevel / xpNeeded) * 100
    return { current: xpInCurrentLevel, needed: xpNeeded, percentage }
  }, [profile?.xp])

  // Insert user into leaderboard
  const leaderboardWithUser = useMemo(() => {
    const userEntry = {
      rank: 4,
      name: user?.username || 'You',
      xp: profile?.xp || 0,
      level: profile?.level || 1,
      isCurrentUser: true,
    }
    return [...leaderboardData.slice(0, 3), userEntry, ...leaderboardData.slice(3)]
  }, [user, profile])

  if (isLoading) {
    return <PageSkeleton />
  }

  return (
    <motion.div
      className="space-y-8"
      initial="hidden"
      animate="show"
      variants={staggerContainer}
    >
      {/* Welcome Banner */}
      <motion.div variants={staggerItem}>
        <Card
          variant="gradient"
          padding="lg"
          className="relative overflow-hidden bg-gradient-to-r from-primary-900/50 via-gray-800/50 to-accent-900/50"
        >
          {/* Decorative glow */}
          <div className="absolute top-0 right-0 w-96 h-96 bg-primary-500/10 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none" />
          <div className="absolute bottom-0 left-0 w-64 h-64 bg-accent-500/10 rounded-full blur-3xl translate-y-1/2 -translate-x-1/2 pointer-events-none" />
          
          <div className="relative flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
            <div className="flex items-center gap-4">
              <Avatar name={user?.username || 'User'} size="xl" />
              <div>
                <h1 className="text-2xl lg:text-3xl font-bold text-white mb-1">
                  Welcome back, {user?.username}! 👋
                </h1>
                <p className="text-gray-300">
                  Ready for today's coding adventure? Your streak is on fire!
                </p>
              </div>
            </div>
            
            {/* Quick Stats */}
            <Stack direction="horizontal" gap="md" className="flex-wrap">
              <Card variant="default" padding="sm" className="bg-gray-800/80 backdrop-blur-sm">
                <div className="flex items-center gap-3 px-2">
                  <div className="w-12 h-12 rounded-xl bg-game-level/20 flex items-center justify-center">
                    <span className="text-2xl font-bold text-game-level">
                      {profile?.level || 1}
                    </span>
                  </div>
                  <div>
                    <p className="text-sm text-gray-400">Level</p>
                    <p className="font-bold text-white">{profile?.rank || 'Beginner'}</p>
                  </div>
                </div>
              </Card>
              
              <Card variant="default" padding="sm" className="bg-gray-800/80 backdrop-blur-sm">
                <div className="flex items-center gap-3 px-2">
                  <div className="w-12 h-12 rounded-xl bg-game-xp/20 flex items-center justify-center">
                    <span className="text-xl">⭐</span>
                  </div>
                  <div>
                    <p className="text-sm text-gray-400">Total XP</p>
                    <p className="font-bold text-game-xp">{formatNumber(profile?.xp || 0)}</p>
                  </div>
                </div>
              </Card>
              
              <Card variant="default" padding="sm" className="bg-gray-800/80 backdrop-blur-sm">
                <div className="flex items-center gap-3 px-2">
                  <div className="w-12 h-12 rounded-xl bg-game-streak/20 flex items-center justify-center">
                    <span className="text-xl">🔥</span>
                  </div>
                  <div>
                    <p className="text-sm text-gray-400">Day Streak</p>
                    <p className="font-bold text-game-streak">{profile?.current_streak || 0}</p>
                  </div>
                </div>
              </Card>
            </Stack>
          </div>

          {/* XP Progress Bar */}
          <div className="relative mt-6">
            <div className="flex items-center justify-between text-sm mb-2">
              <span className="text-gray-400">Level Progress</span>
              <span className="text-primary-400 font-medium">
                {xpProgress.current} / {xpProgress.needed} XP
              </span>
            </div>
            <ProgressBar 
              value={xpProgress.percentage} 
              variant="gradient" 
              size="md"
              animate
            />
          </div>
        </Card>
      </motion.div>

      {/* Quick Play */}
      <motion.div variants={staggerItem}>
        <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
          <PlayIcon className="w-5 h-5 text-primary-400" />
          Quick Play
        </h2>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {quickPlayModes.map((mode, index) => {
            const modeConfig = GAME_MODES[mode.key]
            return (
              <motion.div
                key={mode.key}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <Link to={`/games?mode=${mode.key}`}>
                  <Card
                    variant="default"
                    padding="lg"
                    hoverable
                    clickable
                    className="h-full group"
                  >
                    <div className={cn('h-1 -mx-8 -mt-8 mb-4 bg-gradient-to-r', modeConfig.color)} />
                    <span className="text-4xl mb-3 block group-hover:scale-110 transition-transform duration-300">
                      {modeConfig.icon}
                    </span>
                    <h3 className="font-bold text-white">{modeConfig.name}</h3>
                    <p className="text-gray-400 text-sm">{mode.description}</p>
                  </Card>
                </Link>
              </motion.div>
            )
          })}
        </div>
      </motion.div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Daily Challenge */}
        <motion.div variants={staggerItem}>
          <Card variant="default" padding="md">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-lg bg-accent-500/20 flex items-center justify-center">
                <FireIcon className="w-6 h-6 text-accent-400" />
              </div>
              <h3 className="font-bold text-white">Daily Challenge</h3>
              <Badge variant="warning" size="sm" className="ml-auto">New</Badge>
            </div>
            
            <Card variant="default" padding="sm" className="bg-gray-900/50 mb-4">
              <h4 className="font-medium text-white mb-2">Palindrome Checker</h4>
              <p className="text-gray-400 text-sm mb-3">
                Write a function that checks if a string is a palindrome.
              </p>
              <Stack direction="horizontal" gap="sm">
                <Badge variant="success">Easy</Badge>
                <Badge variant="primary" icon={<SparklesIcon className="w-3 h-3" />}>
                  +50 XP
                </Badge>
              </Stack>
            </Card>
            
            <Link to="/challenge/daily">
              <Button 
                variant="accent" 
                fullWidth
                leftIcon={<PlayIcon className="w-5 h-5" />}
              >
                Start Challenge
              </Button>
            </Link>
          </Card>
        </motion.div>

        {/* Recent Activity */}
        <motion.div variants={staggerItem}>
          <Card variant="default" padding="md">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-lg bg-primary-500/20 flex items-center justify-center">
                <ClockIcon className="w-6 h-6 text-primary-400" />
              </div>
              <h3 className="font-bold text-white">Recent Challenges</h3>
            </div>
            
            <div className="space-y-2">
              {recentChallenges.map((challenge) => (
                <Card
                  key={challenge.id}
                  variant="default"
                  padding="sm"
                  className="bg-gray-900/50 flex items-center justify-between"
                >
                  <div className="flex items-center gap-3">
                    <span className={cn(
                      'w-6 h-6 rounded-full flex items-center justify-center text-sm',
                      challenge.completed 
                        ? 'bg-green-500/20 text-green-400' 
                        : 'bg-gray-700 text-gray-500'
                    )}>
                      {challenge.completed ? '✓' : '○'}
                    </span>
                    <span className="text-white text-sm font-medium">{challenge.title}</span>
                  </div>
                  <Badge
                    variant={
                      challenge.difficulty === 'easy' ? 'success' :
                      challenge.difficulty === 'medium' ? 'warning' : 'danger'
                    }
                    size="sm"
                  >
                    {challenge.difficulty}
                  </Badge>
                </Card>
              ))}
            </div>
            
            <Link to="/games">
              <Button variant="ghost" fullWidth className="mt-4">
                View All
                <ArrowRightIcon className="w-4 h-4 ml-2" />
              </Button>
            </Link>
          </Card>
        </motion.div>

        {/* Recent Badges */}
        <motion.div variants={staggerItem}>
          <Card variant="default" padding="md">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-lg bg-game-badge/20 flex items-center justify-center">
                <TrophyIcon className="w-6 h-6 text-game-badge" />
              </div>
              <h3 className="font-bold text-white">Recent Badges</h3>
            </div>
            
            <div className="grid grid-cols-3 gap-2 mb-4">
              {recentBadges.map((badge, index) => (
                <Card
                  key={index}
                  variant="default"
                  padding="sm"
                  className={cn(
                    'bg-gray-900/50 text-center group cursor-pointer transition-all',
                    !badge.earned && 'opacity-40 grayscale'
                  )}
                  hoverable={badge.earned}
                >
                  <span className="text-2xl block mb-1 group-hover:scale-110 transition-transform">
                    {badge.icon}
                  </span>
                  <span className="text-xs text-gray-400 group-hover:text-white transition-colors">
                    {badge.name}
                  </span>
                </Card>
              ))}
            </div>
            
            <Link to="/profile#badges">
              <Button variant="ghost" fullWidth>
                View All Badges
                <ArrowRightIcon className="w-4 h-4 ml-2" />
              </Button>
            </Link>
          </Card>
        </motion.div>
      </div>

      {/* Leaderboard Preview */}
      <motion.div variants={staggerItem}>
        <Card variant="default" padding="md">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-yellow-500/20 flex items-center justify-center">
                <ChartBarIcon className="w-6 h-6 text-yellow-400" />
              </div>
              <h3 className="font-bold text-white">Weekly Leaderboard</h3>
            </div>
            <Link 
              to="/leaderboard" 
              className="text-primary-400 hover:text-primary-300 text-sm font-medium flex items-center gap-1 transition-colors"
            >
              View Full Rankings
              <ArrowRightIcon className="w-4 h-4" />
            </Link>
          </div>
          
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-gray-400 text-sm border-b border-gray-700/50">
                  <th className="text-left pb-3 font-medium">Rank</th>
                  <th className="text-left pb-3 font-medium">Player</th>
                  <th className="text-right pb-3 font-medium">XP</th>
                  <th className="text-right pb-3 font-medium">Level</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-700/50">
                {leaderboardWithUser.map((player: any) => (
                  <tr
                    key={player.rank}
                    className={cn(
                      'transition-colors',
                      player.isCurrentUser && 'bg-primary-500/10'
                    )}
                  >
                    <td className="py-3">
                      <span className={cn(
                        'w-8 h-8 inline-flex items-center justify-center rounded-full font-bold text-sm',
                        player.rank === 1 && 'bg-yellow-500 text-yellow-900',
                        player.rank === 2 && 'bg-gray-400 text-gray-900',
                        player.rank === 3 && 'bg-amber-700 text-amber-100',
                        player.rank > 3 && 'bg-gray-700 text-gray-300'
                      )}>
                        {player.rank}
                      </span>
                    </td>
                    <td className="py-3">
                      <div className="flex items-center gap-3">
                        <Avatar name={player.name} size="sm" />
                        <span className={cn(
                          'font-medium',
                          player.isCurrentUser ? 'text-primary-400' : 'text-white'
                        )}>
                          {player.name}
                          {player.isCurrentUser && (
                            <span className="text-gray-400 ml-1">(You)</span>
                          )}
                        </span>
                      </div>
                    </td>
                    <td className="py-3 text-right">
                      <span className="text-game-xp font-medium">
                        {formatNumber(player.xp)}
                      </span>
                    </td>
                    <td className="py-3 text-right">
                      <Badge variant="primary" size="sm">
                        Lvl {player.level}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </motion.div>
    </motion.div>
  )
}
