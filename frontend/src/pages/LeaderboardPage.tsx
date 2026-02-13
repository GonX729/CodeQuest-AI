import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  TrophyIcon,
  FireIcon,
  ChartBarIcon,
  GlobeAltIcon,
  UserGroupIcon,
  SparklesIcon,
  ArrowUpIcon,
  ArrowDownIcon,
  MinusIcon,
} from '@heroicons/react/24/outline'
import { cn, formatNumber } from '../lib/utils'
import { TRANSITIONS } from '../lib/constants'
import Button from '../components/ui/Button'
import Card, { StatCard } from '../components/ui/Card/index'
import { 
  Badge, 
  Avatar,
} from '../components/ui/Layout'
import { LeaderboardSkeleton } from '../components/ui/Skeleton'

type TimeRange = 'daily' | 'weekly' | 'monthly' | 'allTime'
type LeaderboardType = 'xp' | 'streak' | 'wins' | 'challenges'
type ViewMode = 'global' | 'friends'

interface LeaderboardEntry {
  rank: number
  user: {
    id: string
    username: string
    avatar?: string
    level: number
    country?: string
  }
  value: number
  change: number
  isCurrentUser?: boolean
}

// Mock leaderboard data
const mockLeaderboardData: LeaderboardEntry[] = [
  { rank: 1, user: { id: '1', username: 'CodeMaster', level: 42, country: '🇺🇸' }, value: 15420, change: 0 },
  { rank: 2, user: { id: '2', username: 'AlgoQueen', level: 38, country: '🇬🇧' }, value: 14890, change: 2 },
  { rank: 3, user: { id: '3', username: 'ByteNinja', level: 36, country: '🇯🇵' }, value: 14250, change: -1 },
  { rank: 4, user: { id: '4', username: 'DevWizard', level: 35, country: '🇩🇪' }, value: 13800, change: 1 },
  { rank: 5, user: { id: '5', username: 'CodeKnight', level: 33, country: '🇨🇦' }, value: 12950, change: -2 },
  { rank: 6, user: { id: '6', username: 'PixelPro', level: 32, country: '🇦🇺' }, value: 12400, change: 3 },
  { rank: 7, user: { id: '7', username: 'BugSlayer', level: 31, country: '🇫🇷' }, value: 11850, change: 0 },
  { rank: 8, user: { id: '8', username: 'LoopLord', level: 30, country: '🇧🇷' }, value: 11200, change: -1 },
  { rank: 9, user: { id: '9', username: 'RecursionRuler', level: 29, country: '🇮🇳' }, value: 10800, change: 2 },
  { rank: 10, user: { id: '10', username: 'SyntaxStar', level: 28, country: '🇰🇷' }, value: 10350, change: -2 },
]

const userRankData: LeaderboardEntry = {
  rank: 156,
  user: { id: 'me', username: 'You', level: 12, country: '🌍' },
  value: 2450,
  change: 5,
  isCurrentUser: true,
}

const timeRanges: { id: TimeRange; label: string }[] = [
  { id: 'daily', label: 'Today' },
  { id: 'weekly', label: 'This Week' },
  { id: 'monthly', label: 'This Month' },
  { id: 'allTime', label: 'All Time' },
]

const leaderboardTypes: { id: LeaderboardType; label: string; icon: typeof SparklesIcon }[] = [
  { id: 'xp', label: 'XP', icon: SparklesIcon },
  { id: 'streak', label: 'Streak', icon: FireIcon },
  { id: 'wins', label: 'Wins', icon: TrophyIcon },
  { id: 'challenges', label: 'Solved', icon: ChartBarIcon },
]

// Animation variants
const containerVariants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.05 },
  },
}

const rowVariants = {
  hidden: { opacity: 0, x: -20 },
  show: { opacity: 1, x: 0 },
}

export default function LeaderboardPage() {
  const [timeRange, setTimeRange] = useState<TimeRange>('weekly')
  const [leaderboardType, setLeaderboardType] = useState<LeaderboardType>('xp')
  const [viewMode, setViewMode] = useState<ViewMode>('global')
  const [isLoading] = useState(false)

  const formatValue = (value: number, type: LeaderboardType) => {
    if (type === 'xp') return formatNumber(value)
    if (type === 'streak') return `${value} days`
    if (type === 'wins') return `${value} wins`
    return `${value} solved`
  }

  const getValueColor = (type: LeaderboardType) => {
    switch (type) {
      case 'xp': return 'text-game-xp'
      case 'streak': return 'text-game-streak'
      case 'wins': return 'text-yellow-400'
      case 'challenges': return 'text-primary-400'
    }
  }

  const top3 = mockLeaderboardData.slice(0, 3)
  const rest = mockLeaderboardData.slice(3)

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div 
        className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={TRANSITIONS.spring}
      >
        <div>
          <h1 className="text-3xl lg:text-4xl font-bold text-white mb-2 flex items-center gap-3">
            <span className="text-4xl">🏆</span>
            Leaderboard
          </h1>
          <p className="text-gray-400 text-lg">
            Compete with coders worldwide and climb the ranks!
          </p>
        </div>

        {/* View Mode Toggle */}
        <div className="flex gap-2 p-1 bg-gray-800/50 rounded-xl">
          <Button
            variant={viewMode === 'global' ? 'primary' : 'ghost'}
            size="sm"
            leftIcon={<GlobeAltIcon className="w-4 h-4" />}
            onClick={() => setViewMode('global')}
          >
            Global
          </Button>
          <Button
            variant={viewMode === 'friends' ? 'primary' : 'ghost'}
            size="sm"
            leftIcon={<UserGroupIcon className="w-4 h-4" />}
            onClick={() => setViewMode('friends')}
          >
            Friends
          </Button>
        </div>
      </motion.div>

      {/* Stats Cards */}
      <motion.div 
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4"
        variants={containerVariants}
        initial="hidden"
        animate="show"
      >
        <motion.div variants={rowVariants}>
          <StatCard
            title="Your Rank"
            value={`#${userRankData.rank}`}
            icon={<TrophyIcon className="w-6 h-6 text-game-xp" />}
            accentColor="xp"
            change={{ value: userRankData.change, type: 'increase' }}
          />
        </motion.div>
        <motion.div variants={rowVariants}>
          <StatCard
            title="Total XP"
            value={formatNumber(userRankData.value)}
            icon={<SparklesIcon className="w-6 h-6 text-game-level" />}
            accentColor="level"
          />
        </motion.div>
        <motion.div variants={rowVariants}>
          <StatCard
            title="Weekly Change"
            value={`↑ ${userRankData.change}`}
            icon={<FireIcon className="w-6 h-6 text-game-streak" />}
            accentColor="streak"
          />
        </motion.div>
        <motion.div variants={rowVariants}>
          <StatCard
            title="Top 10 Distance"
            value={`${formatNumber(mockLeaderboardData[9].value - userRankData.value)} XP`}
            icon={<ChartBarIcon className="w-6 h-6 text-primary-400" />}
            accentColor="primary"
          />
        </motion.div>
      </motion.div>

      {/* Filters */}
      <motion.div 
        className="flex flex-col sm:flex-row gap-4"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.2 }}
      >
        {/* Time Range */}
        <div className="flex gap-1 p-1 bg-gray-800/50 rounded-xl overflow-x-auto">
          {timeRanges.map((range) => (
            <button
              key={range.id}
              onClick={() => setTimeRange(range.id)}
              className={cn(
                'px-4 py-2 rounded-lg text-sm font-medium transition-all whitespace-nowrap',
                timeRange === range.id
                  ? 'bg-primary-600 text-white shadow-lg shadow-primary-600/25'
                  : 'text-gray-400 hover:text-white hover:bg-gray-700/50'
              )}
            >
              {range.label}
            </button>
          ))}
        </div>

        {/* Type Filter */}
        <div className="flex gap-1 p-1 bg-gray-800/50 rounded-xl overflow-x-auto">
          {leaderboardTypes.map((type) => (
            <button
              key={type.id}
              onClick={() => setLeaderboardType(type.id)}
              className={cn(
                'flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all whitespace-nowrap',
                leaderboardType === type.id
                  ? 'bg-primary-600 text-white shadow-lg shadow-primary-600/25'
                  : 'text-gray-400 hover:text-white hover:bg-gray-700/50'
              )}
            >
              <type.icon className="w-4 h-4" />
              {type.label}
            </button>
          ))}
        </div>
      </motion.div>

      {/* Main Leaderboard Card */}
      {isLoading ? (
        <LeaderboardSkeleton />
      ) : (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <Card variant="elevated" padding="none" className="overflow-hidden">
            {/* Top 3 Podium */}
            <div className="p-8 bg-gradient-to-b from-yellow-500/10 via-gray-500/5 to-transparent">
              <div className="flex items-end justify-center gap-4 lg:gap-8">
                {/* 2nd Place */}
                <motion.div
                  initial={{ y: 40, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  transition={{ delay: 0.5 }}
                  className="flex flex-col items-center"
                >
                  <div className="relative mb-3">
                    <div className="w-16 h-16 lg:w-20 lg:h-20 rounded-full bg-gradient-to-br from-gray-400 to-gray-500 border-4 border-gray-300 flex items-center justify-center text-2xl lg:text-3xl shadow-lg">
                      {top3[1].user.country}
                    </div>
                    <div className="absolute -bottom-2 -right-2 w-8 h-8 rounded-full bg-gray-400 flex items-center justify-center text-sm font-bold text-gray-900 shadow-md">
                      2
                    </div>
                  </div>
                  <p className="font-bold text-white text-sm lg:text-base">{top3[1].user.username}</p>
                  <Badge variant="default" size="sm" className="mt-1">
                    Lvl {top3[1].user.level}
                  </Badge>
                  <div className="mt-2 px-3 py-1.5 bg-gray-400/20 rounded-full">
                    <span className={cn('text-sm font-medium', getValueColor(leaderboardType))}>
                      {formatValue(top3[1].value, leaderboardType)}
                    </span>
                  </div>
                  <div className="w-20 lg:w-28 h-16 lg:h-24 bg-gradient-to-t from-gray-500/30 to-gray-400/20 rounded-t-xl mt-4 flex items-center justify-center">
                    <span className="text-3xl lg:text-4xl">🥈</span>
                  </div>
                </motion.div>

                {/* 1st Place */}
                <motion.div
                  initial={{ y: 40, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  transition={{ delay: 0.4 }}
                  className="flex flex-col items-center"
                >
                  <div className="relative mb-3">
                    <motion.div
                      className="w-20 h-20 lg:w-24 lg:h-24 rounded-full bg-gradient-to-br from-yellow-400 to-yellow-600 border-4 border-yellow-300 flex items-center justify-center text-3xl lg:text-4xl shadow-xl shadow-yellow-500/30"
                      animate={{ 
                        boxShadow: [
                          '0 0 20px rgba(234, 179, 8, 0.3)',
                          '0 0 40px rgba(234, 179, 8, 0.5)',
                          '0 0 20px rgba(234, 179, 8, 0.3)'
                        ]
                      }}
                      transition={{ duration: 2, repeat: Infinity }}
                    >
                      {top3[0].user.country}
                    </motion.div>
                    <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                      <span className="text-2xl">👑</span>
                    </div>
                    <div className="absolute -bottom-2 -right-2 w-8 h-8 rounded-full bg-yellow-500 flex items-center justify-center text-sm font-bold text-yellow-900 shadow-md">
                      1
                    </div>
                  </div>
                  <p className="font-bold text-white text-base lg:text-lg">{top3[0].user.username}</p>
                  <Badge variant="warning" size="sm" className="mt-1">
                    Lvl {top3[0].user.level}
                  </Badge>
                  <div className="mt-2 px-4 py-1.5 bg-yellow-500/20 rounded-full border border-yellow-500/30">
                    <span className={cn('text-sm font-bold', getValueColor(leaderboardType))}>
                      {formatValue(top3[0].value, leaderboardType)}
                    </span>
                  </div>
                  <div className="w-24 lg:w-32 h-24 lg:h-32 bg-gradient-to-t from-yellow-600/30 to-yellow-500/20 rounded-t-xl mt-4 flex items-center justify-center">
                    <span className="text-4xl lg:text-5xl">🥇</span>
                  </div>
                </motion.div>

                {/* 3rd Place */}
                <motion.div
                  initial={{ y: 40, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  transition={{ delay: 0.6 }}
                  className="flex flex-col items-center"
                >
                  <div className="relative mb-3">
                    <div className="w-16 h-16 lg:w-20 lg:h-20 rounded-full bg-gradient-to-br from-amber-600 to-amber-700 border-4 border-amber-500 flex items-center justify-center text-2xl lg:text-3xl shadow-lg">
                      {top3[2].user.country}
                    </div>
                    <div className="absolute -bottom-2 -right-2 w-8 h-8 rounded-full bg-amber-600 flex items-center justify-center text-sm font-bold text-amber-100 shadow-md">
                      3
                    </div>
                  </div>
                  <p className="font-bold text-white text-sm lg:text-base">{top3[2].user.username}</p>
                  <Badge variant="default" size="sm" className="mt-1">
                    Lvl {top3[2].user.level}
                  </Badge>
                  <div className="mt-2 px-3 py-1.5 bg-amber-600/20 rounded-full">
                    <span className={cn('text-sm font-medium', getValueColor(leaderboardType))}>
                      {formatValue(top3[2].value, leaderboardType)}
                    </span>
                  </div>
                  <div className="w-20 lg:w-28 h-12 lg:h-20 bg-gradient-to-t from-amber-700/30 to-amber-600/20 rounded-t-xl mt-4 flex items-center justify-center">
                    <span className="text-3xl lg:text-4xl">🥉</span>
                  </div>
                </motion.div>
              </div>
            </div>

            {/* Rest of Leaderboard Table */}
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-700/50">
                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">Rank</th>
                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">Player</th>
                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">Level</th>
                    <th className="px-6 py-4 text-right text-sm font-medium text-gray-400">
                      {leaderboardTypes.find(t => t.id === leaderboardType)?.label}
                    </th>
                    <th className="px-6 py-4 text-right text-sm font-medium text-gray-400">Change</th>
                  </tr>
                </thead>
                <motion.tbody
                  variants={containerVariants}
                  initial="hidden"
                  animate="show"
                >
                  {rest.map((entry) => (
                    <motion.tr
                      key={entry.user.id}
                      variants={rowVariants}
                      className="border-b border-gray-800/50 hover:bg-gray-800/30 transition-colors"
                    >
                      <td className="px-6 py-4">
                        <span className="w-8 h-8 inline-flex items-center justify-center rounded-full bg-gray-700/50 text-gray-300 font-medium text-sm">
                          {entry.rank}
                        </span>
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 rounded-full bg-gray-700 flex items-center justify-center text-xl">
                            {entry.user.country}
                          </div>
                          <span className="font-medium text-white">{entry.user.username}</span>
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <Badge variant="primary" size="sm">
                          Lvl {entry.user.level}
                        </Badge>
                      </td>
                      <td className="px-6 py-4 text-right">
                        <span className={cn('font-medium', getValueColor(leaderboardType))}>
                          {formatValue(entry.value, leaderboardType)}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-right">
                        <RankChange change={entry.change} />
                      </td>
                    </motion.tr>
                  ))}
                  
                  {/* User's Row - Highlighted */}
                  <motion.tr
                    variants={rowVariants}
                    className="bg-primary-500/10 border-2 border-primary-500/30"
                  >
                    <td className="px-6 py-4">
                      <span className="w-8 h-8 inline-flex items-center justify-center rounded-full bg-primary-500/20 text-primary-400 font-bold text-sm">
                        {userRankData.rank}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-3">
                        <Avatar name={userRankData.user.username} size="sm" />
                        <span className="font-bold text-primary-400">{userRankData.user.username}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <Badge variant="info" size="sm">
                        Lvl {userRankData.user.level}
                      </Badge>
                    </td>
                    <td className="px-6 py-4 text-right">
                      <span className={cn('font-bold', getValueColor(leaderboardType))}>
                        {formatValue(userRankData.value, leaderboardType)}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-right">
                      <RankChange change={userRankData.change} />
                    </td>
                  </motion.tr>
                </motion.tbody>
              </table>
            </div>
          </Card>
        </motion.div>
      )}
    </div>
  )
}

// Rank change indicator component
function RankChange({ change }: { change: number }) {
  if (change > 0) {
    return (
      <span className="inline-flex items-center gap-1 text-green-400 font-medium">
        <ArrowUpIcon className="w-4 h-4" />
        {change}
      </span>
    )
  }
  if (change < 0) {
    return (
      <span className="inline-flex items-center gap-1 text-red-400 font-medium">
        <ArrowDownIcon className="w-4 h-4" />
        {Math.abs(change)}
      </span>
    )
  }
  return (
    <span className="inline-flex items-center gap-1 text-gray-500">
      <MinusIcon className="w-4 h-4" />
    </span>
  )
}
