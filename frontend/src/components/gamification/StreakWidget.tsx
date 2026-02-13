import { useEffect, useState } from 'react'
import axios from 'axios'
import { Streak } from '../../types'

export default function StreakWidget() {
  const [streak, setStreak] = useState<Streak | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchStreak()
  }, [])

  const fetchStreak = async () => {
    try {
      const response = await axios.get('/api/v1/gamification/streak/me')
      setStreak(response.data)
    } catch (error) {
      console.error('Error fetching streak:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading || !streak) {
    return null
  }

  return (
    <div className="card p-4 bg-gradient-to-br from-orange-500/10 to-red-500/10 border-orange-500/20">
      <div className="flex items-center gap-4">
        <div className="text-4xl">🔥</div>
        <div className="flex-1">
          <div className="flex items-baseline gap-2 mb-1">
            <span className="text-3xl font-bold text-orange-400">
              {streak.current_streak}
            </span>
            <span className="text-sm text-gray-400">day streak</span>
          </div>
          <p className="text-xs text-gray-400">
            Best: {streak.longest_streak} days
            {streak.freeze_count > 0 && ` • ${streak.max_freezes - streak.freeze_count} freezes left`}
          </p>
        </div>
      </div>
      
      {streak.milestones_achieved.length > 0 && (
        <div className="mt-3 pt-3 border-t border-gray-700">
          <p className="text-xs text-gray-400 mb-2">Milestones achieved:</p>
          <div className="flex gap-2">
            {streak.milestones_achieved.map((milestone) => (
              <span key={milestone} className="badge badge-warning text-xs">
                {milestone} days
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
