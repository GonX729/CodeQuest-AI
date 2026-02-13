import { Outlet, Link } from 'react-router-dom'
import { motion } from 'framer-motion'

export default function AuthLayout() {
  return (
    <div className="min-h-screen bg-gray-900 flex">
      {/* Left side - Branding */}
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-primary-900 via-gray-900 to-accent-900 p-12 flex-col justify-between">
        <div>
          <Link to="/" className="flex items-center gap-3">
            <span className="text-4xl">🎮</span>
            <span className="text-2xl font-bold text-white">CodeQuest AI</span>
          </Link>
        </div>
        
        <div className="space-y-8">
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="text-4xl font-bold text-white leading-tight"
          >
            Learn to Code.<br />
            <span className="gradient-text">Play to Master.</span>
          </motion.h1>
          
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="text-gray-300 text-lg max-w-md"
          >
            Join thousands of students learning to code through fun, 
            AI-powered challenges and real-time battles.
          </motion.p>
          
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="flex gap-6 text-gray-400"
          >
            <div className="flex items-center gap-2">
              <span className="text-2xl">🏆</span>
              <span>10K+ Players</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-2xl">📚</span>
              <span>500+ Challenges</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-2xl">🤖</span>
              <span>AI Tutor</span>
            </div>
          </motion.div>
        </div>
        
        <div className="text-gray-500 text-sm">
          © 2024 CodeQuest AI. All rights reserved.
        </div>
      </div>
      
      {/* Right side - Auth form */}
      <div className="flex-1 flex items-center justify-center p-8">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.3 }}
          className="w-full max-w-md"
        >
          {/* Mobile logo */}
          <div className="lg:hidden text-center mb-8">
            <Link to="/" className="inline-flex items-center gap-3">
              <span className="text-4xl">🎮</span>
              <span className="text-2xl font-bold text-white">CodeQuest AI</span>
            </Link>
          </div>
          
          <Outlet />
        </motion.div>
      </div>
    </div>
  )
}
