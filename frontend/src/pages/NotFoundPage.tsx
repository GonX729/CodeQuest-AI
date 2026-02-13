import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { HomeIcon, ArrowLeftIcon } from '@heroicons/react/24/outline'

export default function NotFoundPage() {
  return (
    <div className="min-h-screen bg-gray-950 flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center max-w-md"
      >
        {/* 404 Animation */}
        <motion.div
          animate={{ 
            rotate: [0, 10, -10, 10, 0],
            y: [0, -10, 0]
          }}
          transition={{ 
            duration: 2,
            repeat: Infinity,
            repeatType: "reverse"
          }}
          className="text-9xl font-bold mb-8"
        >
          <span className="bg-gradient-to-r from-primary-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
            404
          </span>
        </motion.div>

        {/* Lost in Code */}
        <div className="mb-8">
          <span className="text-6xl">🤔</span>
        </div>

        <h1 className="text-3xl font-bold text-white mb-4">
          Lost in the Code Maze?
        </h1>
        
        <p className="text-gray-400 mb-8">
          Looks like this page got caught in an infinite loop and escaped! 
          Don't worry, even the best coders hit bugs sometimes.
        </p>

        {/* Code snippet */}
        <div className="code-block mb-8 text-left">
          <pre className="text-sm">
            <span className="text-pink-400">try</span> {'{'}
            {'\n'}  <span className="text-gray-500">// Looking for this page...</span>
            {'\n'}  <span className="text-blue-400">findPage</span>(<span className="text-yellow-400">"{window.location.pathname}"</span>);
            {'\n'}{'}'} <span className="text-pink-400">catch</span> (error) {'{'}
            {'\n'}  <span className="text-red-400">throw new</span> <span className="text-green-400">PageNotFoundError</span>();
            {'\n'}  <span className="text-gray-500">// Hint: Try the links below! 👇</span>
            {'\n'}{'}'}
          </pre>
        </div>

        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Link
            to="/"
            className="btn-primary inline-flex items-center justify-center gap-2"
          >
            <HomeIcon className="w-5 h-5" />
            Go Home
          </Link>
          <button
            onClick={() => window.history.back()}
            className="btn-secondary inline-flex items-center justify-center gap-2"
          >
            <ArrowLeftIcon className="w-5 h-5" />
            Go Back
          </button>
        </div>

        {/* Fun suggestions */}
        <div className="mt-12 p-6 bg-gray-900/50 rounded-lg border border-gray-800">
          <p className="text-sm text-gray-500 mb-4">
            While you're here, why not try:
          </p>
          <div className="flex flex-wrap justify-center gap-3">
            <Link
              to="/games"
              className="px-3 py-1 bg-gray-800 hover:bg-gray-700 rounded-full text-sm text-gray-300 transition-colors"
            >
              🎮 Play Games
            </Link>
            <Link
              to="/leaderboard"
              className="px-3 py-1 bg-gray-800 hover:bg-gray-700 rounded-full text-sm text-gray-300 transition-colors"
            >
              🏆 Leaderboard
            </Link>
            <Link
              to="/dashboard"
              className="px-3 py-1 bg-gray-800 hover:bg-gray-700 rounded-full text-sm text-gray-300 transition-colors"
            >
              📊 Dashboard
            </Link>
          </div>
        </div>

        {/* Easter egg hint */}
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 3 }}
          className="mt-8 text-xs text-gray-600"
        >
          Error Code: NaN_BUGS_FOUND • XP Lost: 0 (we're generous 😉)
        </motion.p>
      </motion.div>
    </div>
  )
}
