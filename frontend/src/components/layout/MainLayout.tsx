import { useState } from 'react'
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuthStore } from '../../stores/authStore'
import {
  HomeIcon,
  PlayIcon,
  TrophyIcon,
  UserIcon,
  Cog6ToothIcon,
  ArrowRightOnRectangleIcon,
  Bars3Icon,
  XMarkIcon,
  BellIcon,
  BookOpenIcon,
} from '@heroicons/react/24/outline'
import clsx from 'clsx'

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: HomeIcon },
  { path: '/courses', label: 'Learn', icon: BookOpenIcon },
  { path: '/games', label: 'Game Modes', icon: PlayIcon },
  { path: '/leaderboard', label: 'Leaderboard', icon: TrophyIcon },
  { path: '/profile', label: 'Profile', icon: UserIcon },
  { path: '/settings', label: 'Settings', icon: Cog6ToothIcon },
]

export default function MainLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-gray-900 flex">
      {/* Mobile sidebar backdrop */}
      <AnimatePresence>
        {sidebarOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSidebarOpen(false)}
            className="fixed inset-0 bg-black/50 backdrop-blur-sm z-40 lg:hidden"
          />
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <aside
        className={clsx(
          'fixed lg:static inset-y-0 left-0 z-50 w-64 bg-gray-800 border-r border-gray-700',
          'transform transition-transform duration-300 ease-in-out lg:transform-none',
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        )}
      >
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="p-4 border-b border-gray-700">
            <Link to="/dashboard" className="flex items-center gap-3">
              <span className="text-3xl">🎮</span>
              <span className="text-xl font-bold text-white">CodeQuest AI</span>
            </Link>
          </div>

          {/* User info */}
          <div className="p-4 border-b border-gray-700">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-primary-500 flex items-center justify-center text-white font-bold">
                {user?.username?.[0]?.toUpperCase() || 'U'}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-white font-medium truncate">{user?.username}</p>
                <div className="flex items-center gap-2">
                  <span className="level-badge text-xs">
                    Lvl {user?.profile?.level || 1}
                  </span>
                  <span className="xp-badge text-xs">
                    {user?.profile?.xp || 0} XP
                  </span>
                </div>
              </div>
            </div>
            
            {/* XP Progress bar */}
            <div className="mt-3">
              <div className="progress-bar">
                <div
                  className="progress-bar-fill"
                  style={{ width: `${((user?.profile?.xp || 0) % 1000) / 10}%` }}
                />
              </div>
              <p className="text-xs text-gray-500 mt-1">
                {1000 - ((user?.profile?.xp || 0) % 1000)} XP to next level
              </p>
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
            {navItems.map((item) => {
              const isActive = location.pathname === item.path
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={() => setSidebarOpen(false)}
                  className={clsx(
                    'nav-link',
                    isActive && 'nav-link-active'
                  )}
                >
                  <item.icon className="w-5 h-5" />
                  <span>{item.label}</span>
                </Link>
              )
            })}
          </nav>

          {/* Logout */}
          <div className="p-4 border-t border-gray-700">
            <button
              onClick={handleLogout}
              className="nav-link w-full text-red-400 hover:text-red-300 hover:bg-red-500/10"
            >
              <ArrowRightOnRectangleIcon className="w-5 h-5" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 flex flex-col min-h-screen">
        {/* Header */}
        <header className="bg-gray-800 border-b border-gray-700 px-4 py-3 flex items-center justify-between lg:justify-end">
          {/* Mobile menu button */}
          <button
            onClick={() => setSidebarOpen(true)}
            className="lg:hidden p-2 text-gray-400 hover:text-white"
          >
            <Bars3Icon className="w-6 h-6" />
          </button>

          {/* Header actions */}
          <div className="flex items-center gap-4">
            {/* Streak */}
            <div className="streak-badge">
              🔥 {user?.profile?.current_streak || 0} day streak
            </div>
            
            {/* Notifications */}
            <button className="relative p-2 text-gray-400 hover:text-white">
              <BellIcon className="w-6 h-6" />
              <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full" />
            </button>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 p-4 lg:p-6 overflow-auto">
          <Outlet />
        </main>
      </div>

      {/* Mobile close button */}
      {sidebarOpen && (
        <button
          onClick={() => setSidebarOpen(false)}
          className="fixed top-4 right-4 z-50 p-2 bg-gray-800 rounded-full text-white lg:hidden"
        >
          <XMarkIcon className="w-6 h-6" />
        </button>
      )}
    </div>
  )
}
