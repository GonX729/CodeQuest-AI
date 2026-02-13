import { useEffect, useState } from 'react'
import { useAuthStore } from '../../stores/authStore'

interface XPBarProps {
  compact?: boolean
}

export default function XPBar({ compact = false }: XPBarProps) {
  const { user } = useAuthStore()
  const [xp, setXp] = useState(user?.profile?.xp || 0)
  const [level, setLevel] = useState(user?.profile?.level || 1)

  useEffect(() => {
    if (user?.profile) {
      setXp(user.profile.xp)
      setLevel(user.profile.level)
    }
  }, [user])

  // Calculate XP needed for next level
  const xpForNextLevel = level * 100 + Math.pow(level, 2) * 50
  const xpForCurrentLevel = (level - 1) * 100 + Math.pow(level - 1, 2) * 50
  const xpInCurrentLevel = xp - xpForCurrentLevel
  const xpNeededInLevel = xpForNextLevel - xpForCurrentLevel
  const progress = (xpInCurrentLevel / xpNeededInLevel) * 100

  if (compact) {
    return (
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <span className="text-sm font-bold text-primary-400">Lv {level}</span>
          <span className="text-xs text-gray-400">{xp} XP</span>
        </div>
        <div className="progress-bar flex-1 max-w-[200px]">
          <div className="progress-bar-fill" style={{ width: `${progress}%` }}></div>
        </div>
      </div>
    )
  }

  return (
    <div className="card p-4">
      <div className="flex items-center justify-between mb-2">
        <div>
          <span className="text-2xl font-bold text-primary-400">Level {level}</span>
          <p className="text-sm text-gray-400">{xpInCurrentLevel} / {xpNeededInLevel} XP</p>
        </div>
        <div className="text-right">
          <p className="text-lg font-semibold">{xp.toLocaleString()} XP</p>
          <p className="text-xs text-gray-400">Total</p>
        </div>
      </div>
      
      <div className="progress-bar">
        <div className="progress-bar-fill" style={{ width: `${progress}%` }}></div>
      </div>
      
      <p className="text-xs text-gray-400 mt-2 text-center">
        {xpNeededInLevel - xpInCurrentLevel} XP to next level
      </p>
    </div>
  )
}
