import { useState, useMemo } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuthStore } from '../stores/authStore'
import {
  UserCircleIcon,
  TrophyIcon,
  FireIcon,
  ChartBarIcon,
  CalendarIcon,
  PencilIcon,
  CameraIcon,
  ShieldCheckIcon,
  AcademicCapIcon,
  CheckCircleIcon,
} from '@heroicons/react/24/outline'
import { cn, formatNumber, formatDate } from '../lib/utils'
import { TRANSITIONS } from '../lib/constants'
import Card from '../components/ui/Card/index'
import { 
  Badge, 
  Stack,
  ProgressBar,
  Divider,
} from '../components/ui/Layout'

interface UserBadge {
  id: string
  name: string
  icon: string
  description: string
  earnedAt: string
  rarity: 'common' | 'rare' | 'epic' | 'legendary'
}

interface Achievement {
  id: string
  title: string
  description: string
  progress: number
  total: number
  xpReward: number
  completed: boolean
}

type TabId = 'overview' | 'badges' | 'achievements' | 'stats'

// Mock profile data
const mockProfile = {
  username: 'CodeWarrior',
  email: 'codewarrior@example.com',
  level: 12,
  xp: 2450,
  xpToNextLevel: 3000,
  rank: 156,
  streak: 7,
  maxStreak: 21,
  totalChallenges: 89,
  totalWins: 23,
  accuracy: 78,
  joinedAt: '2024-01-15',
  country: '🌍',
  bio: 'Passionate coder learning to master algorithms one challenge at a time! 🚀',
  favoriteLanguage: 'Python',
  favoriteMode: 'Bug Hunter',
}

const mockBadges: UserBadge[] = [
  { id: '1', name: 'First Steps', icon: '🎯', description: 'Complete your first challenge', earnedAt: '2024-01-16', rarity: 'common' },
  { id: '2', name: 'Bug Squasher', icon: '🐛', description: 'Find 10 bugs in Bug Hunter', earnedAt: '2024-01-20', rarity: 'common' },
  { id: '3', name: 'Speed Demon', icon: '⚡', description: 'Complete Algo Rush under 2 minutes', earnedAt: '2024-01-25', rarity: 'rare' },
  { id: '4', name: 'Week Warrior', icon: '🔥', description: 'Maintain a 7-day streak', earnedAt: '2024-02-01', rarity: 'rare' },
  { id: '5', name: 'Code Master', icon: '👑', description: 'Reach level 10', earnedAt: '2024-02-10', rarity: 'epic' },
  { id: '6', name: 'Perfect Score', icon: '💯', description: 'Get 100% on a hard challenge', earnedAt: '2024-02-15', rarity: 'epic' },
  { id: '7', name: 'Night Owl', icon: '🦉', description: 'Code past midnight 10 times', earnedAt: '2024-02-18', rarity: 'common' },
  { id: '8', name: 'Dragon Slayer', icon: '🐉', description: 'Beat the Master AI', earnedAt: '', rarity: 'legendary' },
]

const mockAchievements: Achievement[] = [
  { id: '1', title: 'Consistent Coder', description: 'Maintain a 30-day streak', progress: 7, total: 30, xpReward: 500, completed: false },
  { id: '2', title: 'Century Club', description: 'Complete 100 challenges', progress: 89, total: 100, xpReward: 1000, completed: false },
  { id: '3', title: 'PvP Champion', description: 'Win 50 Syntax Clash battles', progress: 23, total: 50, xpReward: 750, completed: false },
  { id: '4', title: 'Perfect Week', description: 'Complete daily challenges for 7 days', progress: 7, total: 7, xpReward: 300, completed: true },
  { id: '5', title: 'Language Explorer', description: 'Complete challenges in 5 languages', progress: 3, total: 5, xpReward: 400, completed: false },
  { id: '6', title: 'AI Nemesis', description: 'Beat the Master AI in AI Duel', progress: 0, total: 1, xpReward: 1500, completed: false },
]

const weeklyActivity = [
  { day: 'Mon', challenges: 3 },
  { day: 'Tue', challenges: 5 },
  { day: 'Wed', challenges: 2 },
  { day: 'Thu', challenges: 4 },
  { day: 'Fri', challenges: 6 },
  { day: 'Sat', challenges: 1 },
  { day: 'Sun', challenges: 3 },
]

const gameModeStats = [
  { name: 'Code Maze', icon: '🧩', value: 24, color: 'text-blue-400' },
  { name: 'Bug Hunter', icon: '🐛', value: 31, color: 'text-red-400' },
  { name: 'Algo Rush', icon: '⚡', value: 15, color: 'text-yellow-400' },
  { name: 'Syntax Clash', icon: '⚔️', value: 23, color: 'text-purple-400' },
  { name: 'Build & Run', icon: '🏗️', value: 8, color: 'text-green-400' },
  { name: 'AI Duel', icon: '🤖', value: 12, color: 'text-indigo-400' },
]

const languageStats = [
  { name: 'Python', percentage: 65, color: 'bg-blue-500' },
  { name: 'JavaScript', percentage: 20, color: 'bg-yellow-500' },
  { name: 'Java', percentage: 10, color: 'bg-red-500' },
  { name: 'C++', percentage: 5, color: 'bg-purple-500' },
]

const tabs: { id: TabId; label: string; icon: typeof UserCircleIcon }[] = [
  { id: 'overview', label: 'Overview', icon: UserCircleIcon },
  { id: 'badges', label: 'Badges', icon: ShieldCheckIcon },
  { id: 'achievements', label: 'Achievements', icon: TrophyIcon },
  { id: 'stats', label: 'Statistics', icon: ChartBarIcon },
]

// Animation variants
const containerVariants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.05 },
  },
}

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

export default function ProfilePage() {
  const { user } = useAuthStore()
  const [activeTab, setActiveTab] = useState<TabId>('overview')

  const profile = { ...mockProfile, username: user?.username || mockProfile.username, email: user?.email || mockProfile.email }

  const xpProgress = useMemo(() => {
    return (profile.xp / profile.xpToNextLevel) * 100
  }, [profile.xp, profile.xpToNextLevel])

  const getRarityStyles = (rarity: UserBadge['rarity']) => {
    // Map to consistent styling properties
    const bgColors: Record<UserBadge['rarity'], string> = {
      common: 'bg-gray-500/10',
      rare: 'bg-blue-500/10',
      epic: 'bg-purple-500/10',
      legendary: 'bg-yellow-500/10',
    }
    const borderColors: Record<UserBadge['rarity'], string> = {
      common: 'border-gray-500/30',
      rare: 'border-blue-500/30',
      epic: 'border-purple-500/30',
      legendary: 'border-yellow-500/30',
    }
    return {
      bgGradient: bgColors[rarity],
      borderColor: borderColors[rarity],
      textColor: `text-${rarity === 'legendary' ? 'yellow' : rarity === 'epic' ? 'purple' : rarity === 'rare' ? 'blue' : 'gray'}-400`,
    }
  }

  return (
    <div className="space-y-6">
      {/* Profile Header Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={TRANSITIONS.spring}
      >
        <Card variant="elevated" padding="lg" className="relative overflow-hidden">
          {/* Background decoration */}
          <div className="absolute top-0 right-0 w-64 h-64 bg-primary-500/10 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none" />
          
          <div className="relative flex flex-col lg:flex-row gap-6 items-center lg:items-start">
            {/* Avatar Section */}
            <div className="relative group">
              <div className="w-28 h-28 lg:w-32 lg:h-32 rounded-full bg-gradient-to-br from-primary-500 via-purple-500 to-accent-500 p-1">
                <div className="w-full h-full rounded-full bg-gray-900 flex items-center justify-center text-5xl lg:text-6xl">
                  {profile.country}
                </div>
              </div>
              <button className="absolute bottom-1 right-1 p-2 bg-gray-800 rounded-full border-2 border-gray-700 hover:bg-gray-700 transition-colors opacity-0 group-hover:opacity-100">
                <CameraIcon className="w-4 h-4 text-gray-400" />
              </button>
              <motion.div 
                className="absolute -top-1 -right-1 w-10 h-10 rounded-full bg-game-level flex items-center justify-center text-sm font-bold text-white shadow-lg shadow-game-level/30"
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ type: 'spring', delay: 0.3 }}
              >
                {profile.level}
              </motion.div>
            </div>

            {/* Profile Info */}
            <div className="flex-1 text-center lg:text-left">
              <div className="flex items-center justify-center lg:justify-start gap-3 mb-2">
                <h1 className="text-2xl lg:text-3xl font-bold text-white">{profile.username}</h1>
                <button className="p-1.5 text-gray-500 hover:text-white hover:bg-gray-700 rounded-lg transition-colors">
                  <PencilIcon className="w-4 h-4" />
                </button>
              </div>
              
              <p className="text-gray-400 mb-4 max-w-lg">{profile.bio}</p>
              
              <Stack direction="horizontal" gap="md" className="justify-center lg:justify-start flex-wrap">
                <span className="flex items-center gap-1.5 text-sm text-gray-400">
                  <CalendarIcon className="w-4 h-4" />
                  Joined {formatDate(new Date(profile.joinedAt))}
                </span>
                <span className="flex items-center gap-1.5 text-sm text-gray-400">
                  <AcademicCapIcon className="w-4 h-4" />
                  {profile.favoriteLanguage}
                </span>
                <span className="flex items-center gap-1.5 text-sm text-game-streak">
                  <FireIcon className="w-4 h-4" />
                  {profile.streak} day streak
                </span>
              </Stack>
            </div>

            {/* Quick Stats */}
            <div className="grid grid-cols-2 gap-3 w-full lg:w-auto">
              <Card variant="default" padding="sm" className="bg-gray-900/50 text-center">
                <p className="text-2xl font-bold text-game-xp">{formatNumber(profile.xp)}</p>
                <p className="text-xs text-gray-500">Total XP</p>
              </Card>
              <Card variant="default" padding="sm" className="bg-gray-900/50 text-center">
                <p className="text-2xl font-bold text-primary-400">#{profile.rank}</p>
                <p className="text-xs text-gray-500">Global Rank</p>
              </Card>
              <Card variant="default" padding="sm" className="bg-gray-900/50 text-center">
                <p className="text-2xl font-bold text-white">{profile.totalChallenges}</p>
                <p className="text-xs text-gray-500">Challenges</p>
              </Card>
              <Card variant="default" padding="sm" className="bg-gray-900/50 text-center">
                <p className="text-2xl font-bold text-green-400">{profile.accuracy}%</p>
                <p className="text-xs text-gray-500">Accuracy</p>
              </Card>
            </div>
          </div>

          {/* XP Progress */}
          <Divider className="my-6" />
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-gray-400">Level {profile.level} Progress</span>
              <span className="text-sm text-primary-400 font-medium">
                {formatNumber(profile.xp)} / {formatNumber(profile.xpToNextLevel)} XP
              </span>
            </div>
            <ProgressBar value={xpProgress} variant="gradient" size="md" animate />
            <p className="text-xs text-gray-500 mt-2">
              {formatNumber(profile.xpToNextLevel - profile.xp)} XP to Level {profile.level + 1}
            </p>
          </div>
        </Card>
      </motion.div>

      {/* Tabs */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.2 }}
        className="flex gap-1 p-1 bg-gray-800/50 rounded-xl overflow-x-auto"
      >
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={cn(
              'flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all whitespace-nowrap',
              activeTab === tab.id
                ? 'bg-primary-600 text-white shadow-lg shadow-primary-600/25'
                : 'text-gray-400 hover:text-white hover:bg-gray-700/50'
            )}
          >
            <tab.icon className="w-4 h-4" />
            {tab.label}
          </button>
        ))}
      </motion.div>

      {/* Tab Content */}
      <AnimatePresence mode="wait">
        {activeTab === 'overview' && (
          <motion.div
            key="overview"
            variants={containerVariants}
            initial="hidden"
            animate="show"
            exit={{ opacity: 0 }}
            className="grid grid-cols-1 lg:grid-cols-2 gap-6"
          >
            {/* Recent Badges */}
            <motion.div variants={itemVariants}>
              <Card variant="default" padding="lg">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-lg font-bold text-white flex items-center gap-2">
                    <ShieldCheckIcon className="w-5 h-5 text-primary-400" />
                    Recent Badges
                  </h2>
                  <button 
                    onClick={() => setActiveTab('badges')}
                    className="text-sm text-primary-400 hover:text-primary-300 transition-colors"
                  >
                    View All →
                  </button>
                </div>
                <div className="grid grid-cols-3 gap-3">
                  {mockBadges.filter(b => b.earnedAt).slice(0, 6).map((badge) => {
                    const styles = getRarityStyles(badge.rarity)
                    return (
                      <motion.div
                        key={badge.id}
                        whileHover={{ scale: 1.05, y: -2 }}
                        className={cn(
                          'p-3 rounded-xl text-center cursor-pointer border transition-all',
                          styles.bgGradient,
                          styles.borderColor
                        )}
                      >
                        <span className="text-3xl block">{badge.icon}</span>
                        <p className="text-xs text-gray-400 mt-1 truncate">{badge.name}</p>
                      </motion.div>
                    )
                  })}
                </div>
              </Card>
            </motion.div>

            {/* Weekly Activity */}
            <motion.div variants={itemVariants}>
              <Card variant="default" padding="lg">
                <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                  <ChartBarIcon className="w-5 h-5 text-primary-400" />
                  This Week
                </h2>
                <div className="flex items-end justify-between h-32 mb-2">
                  {weeklyActivity.map((day, index) => {
                    const maxChallenges = Math.max(...weeklyActivity.map(d => d.challenges))
                    const heightPercent = (day.challenges / maxChallenges) * 100
                    return (
                      <motion.div 
                        key={day.day} 
                        className="flex flex-col items-center gap-2"
                        initial={{ scaleY: 0 }}
                        animate={{ scaleY: 1 }}
                        transition={{ delay: index * 0.1 }}
                        style={{ transformOrigin: 'bottom' }}
                      >
                        <div
                          className="w-8 lg:w-10 bg-gradient-to-t from-primary-600 to-primary-400 rounded-t-lg transition-all hover:from-primary-500 hover:to-primary-300"
                          style={{ height: `${heightPercent}%`, minHeight: '8px' }}
                        />
                        <span className="text-xs text-gray-500">{day.day}</span>
                      </motion.div>
                    )
                  })}
                </div>
                <p className="text-sm text-gray-400 text-center border-t border-gray-700/50 pt-3">
                  <span className="text-white font-medium">
                    {weeklyActivity.reduce((a, b) => a + b.challenges, 0)}
                  </span> challenges completed this week
                </p>
              </Card>
            </motion.div>
          </motion.div>
        )}

        {activeTab === 'badges' && (
          <motion.div
            key="badges"
            variants={containerVariants}
            initial="hidden"
            animate="show"
            exit={{ opacity: 0 }}
            className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4"
          >
            {mockBadges.map((badge) => {
              const styles = getRarityStyles(badge.rarity)
              const earned = !!badge.earnedAt
              return (
                <motion.div
                  key={badge.id}
                  variants={itemVariants}
                  whileHover={earned ? { scale: 1.02, y: -4 } : {}}
                >
                  <Card 
                    variant="default" 
                    padding="lg"
                    className={cn(
                      'text-center border transition-all',
                      earned ? styles.bgGradient : 'bg-gray-900/50',
                      earned ? styles.borderColor : 'border-gray-800',
                      !earned && 'opacity-50 grayscale'
                    )}
                  >
                    <span className="text-5xl block">{badge.icon}</span>
                    <h3 className="font-bold text-white mt-3">{badge.name}</h3>
                    <p className="text-sm text-gray-400 mt-1">{badge.description}</p>
                    {earned && (
                      <p className="text-xs text-gray-500 mt-3">
                        Earned {formatDate(new Date(badge.earnedAt))}
                      </p>
                    )}
                    <Badge 
                      variant={
                        badge.rarity === 'legendary' ? 'warning' :
                        badge.rarity === 'epic' ? 'info' :
                        badge.rarity === 'rare' ? 'primary' : 'default'
                      }
                      size="sm"
                      className="mt-3 capitalize"
                    >
                      {badge.rarity}
                    </Badge>
                  </Card>
                </motion.div>
              )
            })}
          </motion.div>
        )}

        {activeTab === 'achievements' && (
          <motion.div
            key="achievements"
            variants={containerVariants}
            initial="hidden"
            animate="show"
            exit={{ opacity: 0 }}
            className="space-y-4"
          >
            {mockAchievements.map((achievement) => (
              <motion.div key={achievement.id} variants={itemVariants}>
                <Card 
                  variant="default" 
                  padding="lg"
                  className={cn(
                    'border transition-all',
                    achievement.completed 
                      ? 'border-green-500/30 bg-green-500/5' 
                      : 'border-gray-700/50'
                  )}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-1">
                        <h3 className={cn(
                          'font-bold',
                          achievement.completed ? 'text-green-400' : 'text-white'
                        )}>
                          {achievement.title}
                        </h3>
                        {achievement.completed && (
                          <Badge variant="success" size="sm">
                            <CheckCircleIcon className="w-3 h-3" />
                            Completed
                          </Badge>
                        )}
                      </div>
                      <p className="text-sm text-gray-400">{achievement.description}</p>
                      
                      <div className="mt-4">
                        <div className="flex items-center justify-between text-sm mb-2">
                          <span className="text-gray-500">
                            {achievement.progress} / {achievement.total}
                          </span>
                          <Badge variant="primary" size="sm">
                            +{achievement.xpReward} XP
                          </Badge>
                        </div>
                        <ProgressBar
                          value={(achievement.progress / achievement.total) * 100}
                          variant={achievement.completed ? 'success' : 'primary'}
                          size="sm"
                        />
                      </div>
                    </div>
                  </div>
                </Card>
              </motion.div>
            ))}
          </motion.div>
        )}

        {activeTab === 'stats' && (
          <motion.div
            key="stats"
            variants={containerVariants}
            initial="hidden"
            animate="show"
            exit={{ opacity: 0 }}
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
          >
            {/* Game Mode Stats */}
            <motion.div variants={itemVariants}>
              <Card variant="default" padding="lg">
                <h3 className="font-bold text-white mb-4">Game Mode Stats</h3>
                <div className="space-y-3">
                  {gameModeStats.map((stat) => (
                    <div key={stat.name} className="flex items-center justify-between">
                      <span className="flex items-center gap-2 text-gray-400">
                        <span>{stat.icon}</span>
                        {stat.name}
                      </span>
                      <span className={cn('font-medium', stat.color)}>
                        {stat.value} completed
                      </span>
                    </div>
                  ))}
                </div>
              </Card>
            </motion.div>

            {/* Language Breakdown */}
            <motion.div variants={itemVariants}>
              <Card variant="default" padding="lg">
                <h3 className="font-bold text-white mb-4">Language Breakdown</h3>
                <div className="space-y-4">
                  {languageStats.map((lang) => (
                    <div key={lang.name}>
                      <div className="flex justify-between text-sm mb-1.5">
                        <span className="text-gray-400">{lang.name}</span>
                        <span className="text-white font-medium">{lang.percentage}%</span>
                      </div>
                      <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                        <motion.div
                          className={cn('h-full rounded-full', lang.color)}
                          initial={{ width: 0 }}
                          animate={{ width: `${lang.percentage}%` }}
                          transition={{ duration: 0.8, delay: 0.2 }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </Card>
            </motion.div>

            {/* Performance */}
            <motion.div variants={itemVariants}>
              <Card variant="default" padding="lg">
                <h3 className="font-bold text-white mb-4">Performance</h3>
                <div className="space-y-4">
                  <Card variant="default" padding="md" className="bg-gray-900/50 text-center">
                    <p className="text-4xl font-bold text-green-400">{profile.accuracy}%</p>
                    <p className="text-sm text-gray-500">Success Rate</p>
                  </Card>
                  <div className="grid grid-cols-2 gap-3">
                    <Card variant="default" padding="sm" className="bg-gray-900/50 text-center">
                      <p className="text-xl font-bold text-white">4:32</p>
                      <p className="text-xs text-gray-500">Avg. Time</p>
                    </Card>
                    <Card variant="default" padding="sm" className="bg-gray-900/50 text-center">
                      <p className="text-xl font-bold text-white">2.1</p>
                      <p className="text-xs text-gray-500">Avg. Hints</p>
                    </Card>
                  </div>
                  <Card variant="default" padding="sm" className="bg-gray-900/50 text-center">
                    <p className="text-xl font-bold text-game-streak">{profile.maxStreak}</p>
                    <p className="text-xs text-gray-500">Best Streak (days)</p>
                  </Card>
                </div>
              </Card>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
