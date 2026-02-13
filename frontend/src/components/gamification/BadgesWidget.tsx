import { useEffect, useState } from 'react'
import axios from 'axios'
import { UserBadge } from '../../types'

export default function BadgesWidget() {
  const [badges, setBadges] = useState<UserBadge[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchBadges()
  }, [])

  const fetchBadges = async () => {
    try {
      const response = await axios.get('/api/v1/gamification/badges/me')
      setBadges(response.data.slice(0, 6)) // Show first 6
    } catch (error) {
      console.error('Error fetching badges:', error)
    } finally {
      setLoading(false)
    }
  }

  const getRarityColor = (rarity: string) => {
    const colors = {
      common: 'text-gray-400 border-gray-500',
      uncommon: 'text-green-400 border-green-500',
      rare: 'text-blue-400 border-blue-500',
      epic: 'text-purple-400 border-purple-500',
      legendary: 'text-yellow-400 border-yellow-500',
    }
    return colors[rarity as keyof typeof colors] || colors.common
  }

  if (loading) {
    return (
      <div className="card p-6">
        <div className="animate-pulse space-y-2">
          <div className="h-6 bg-gray-700 rounded w-1/3"></div>
          <div className="grid grid-cols-3 gap-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-20 bg-gray-700 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="card p-6">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-bold">Badges</h3>
        <a href="/profile#badges" className="text-sm text-primary-400 hover:text-primary-300">
          View All →
        </a>
      </div>

      {badges.length === 0 ? (
        <p className="text-gray-400 text-center py-8">
          Complete challenges to earn badges!
        </p>
      ) : (
        <div className="grid grid-cols-3 sm:grid-cols-6 gap-4">
          {badges.map((userBadge) => (
            <div
              key={userBadge.badge.id}
              className={`relative group cursor-pointer border-2 rounded-lg p-3 text-center transition-all hover:scale-105 ${getRarityColor(userBadge.badge.rarity)}`}
              title={userBadge.badge.description}
            >
              <div className="text-3xl mb-1">{userBadge.badge.icon}</div>
              <div className="text-xs font-semibold truncate">
                {userBadge.badge.name}
              </div>
              
              {/* Tooltip */}
              <div className="tooltip opacity-0 group-hover:opacity-100">
                <div className="font-semibold mb-1">{userBadge.badge.name}</div>
                <div className="text-xs mb-1">{userBadge.badge.description}</div>
                <div className="text-xs text-gray-400">
                  Earned {new Date(userBadge.awarded_at).toLocaleDateString()}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
