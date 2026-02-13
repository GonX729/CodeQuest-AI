import { useState, useEffect } from 'react'
import { useParams, useNavigate, useSearchParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import Editor from '@monaco-editor/react'
import { useGameStore } from '../stores/gameStore'
import toast from 'react-hot-toast'
import {
  PlayIcon,
  ArrowPathIcon,
  LightBulbIcon,
  CheckCircleIcon,
  ClockIcon,
} from '@heroicons/react/24/outline'

export default function ChallengePage() {
  const { id } = useParams()
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  
  const gameMode = searchParams.get('mode') || 'code_maze'
  const difficulty = searchParams.get('difficulty') || 'easy'
  
  const {
    activeSession,
    isPlaying,
    isLoading,
    lastResult,
    startGame,
    submitSolution,
    getHint,
    endGame,
  } = useGameStore()

  const [code, setCode] = useState(`# Write your solution here

def solve(input):
    # Your code here
    pass
`)
  const [output, setOutput] = useState('')
  const [hint, setHint] = useState<string | null>(null)
  const [timeElapsed, setTimeElapsed] = useState(0)

  // Initialize game session
  useEffect(() => {
    const initGame = async () => {
      try {
        await startGame(gameMode, id || 'challenge_1', { difficulty })
      } catch (error) {
        toast.error('Failed to start game')
        navigate('/games')
      }
    }
    
    if (!isPlaying && !activeSession) {
      initGame()
    }
    
    return () => {
      // Cleanup on unmount
    }
  }, [gameMode, id, difficulty])

  // Timer
  useEffect(() => {
    if (!isPlaying) return
    
    const interval = setInterval(() => {
      setTimeElapsed(prev => prev + 1)
    }, 1000)
    
    return () => clearInterval(interval)
  }, [isPlaying])

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }

  const handleRunCode = () => {
    // Simulate code execution
    setOutput('Running tests...\n\nTest 1: ✓ Passed\nTest 2: ✓ Passed\nTest 3: Running...')
    
    setTimeout(() => {
      setOutput('Test 1: ✓ Passed\nTest 2: ✓ Passed\nTest 3: ✓ Passed\n\nAll tests passed!')
    }, 1500)
  }

  const handleSubmit = async () => {
    try {
      const result = await submitSolution(code)
      
      if (result.success) {
        toast.success(`Challenge completed! +${result.total_xp} XP`)
      } else {
        toast.error('Some tests failed. Try again!')
      }
    } catch (error) {
      toast.error('Submission failed')
    }
  }

  const handleGetHint = async () => {
    const hintText = await getHint(activeSession?.hints_used || 0)
    if (hintText) {
      setHint(hintText)
      toast('Hint revealed! -10 XP penalty', { icon: '💡' })
    } else {
      toast.error('No more hints available')
    }
  }

  const handleReset = () => {
    setCode(`# Write your solution here

def solve(input):
    # Your code here
    pass
`)
    setOutput('')
    setHint(null)
  }

  const handleQuit = async () => {
    await endGame()
    navigate('/games')
  }

  return (
    <div className="h-[calc(100vh-8rem)] flex flex-col animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-4">
          <span className="text-3xl">
            {gameMode === 'code_maze' ? '🧩' :
             gameMode === 'bug_hunter' ? '🐛' :
             gameMode === 'algo_rush' ? '⚡' :
             gameMode === 'syntax_clash' ? '⚔️' :
             gameMode === 'build_run' ? '🏗️' : '🤖'}
          </span>
          <div>
            <h1 className="text-xl font-bold text-white">
              {id === 'daily' ? 'Daily Challenge' : 'Two Sum'}
            </h1>
            <div className="flex items-center gap-2 text-sm">
              <span className={`badge ${
                difficulty === 'easy' ? 'badge-success' :
                difficulty === 'medium' ? 'badge-warning' :
                'badge-danger'
              }`}>
                {difficulty}
              </span>
              <span className="xp-badge">+100 XP</span>
            </div>
          </div>
        </div>
        
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 text-gray-400">
            <ClockIcon className="w-5 h-5" />
            <span className="font-mono text-lg">{formatTime(timeElapsed)}</span>
          </div>
          
          <button onClick={handleQuit} className="btn-ghost text-red-400">
            Quit
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-4 min-h-0">
        {/* Problem Description */}
        <div className="card p-6 overflow-auto">
          <h2 className="text-lg font-bold text-white mb-4">Problem</h2>
          
          <div className="prose prose-invert max-w-none">
            <p className="text-gray-300">
              Given an array of integers <code>nums</code> and an integer <code>target</code>,
              return indices of the two numbers such that they add up to <code>target</code>.
            </p>
            
            <p className="text-gray-400 text-sm mt-4">
              You may assume that each input would have exactly one solution,
              and you may not use the same element twice.
            </p>
            
            <h3 className="text-white mt-6 mb-3">Example</h3>
            <div className="code-block">
              <span className="text-gray-500">Input:</span> nums = [2,7,11,15], target = 9{'\n'}
              <span className="text-gray-500">Output:</span> [0,1]{'\n'}
              <span className="text-gray-500">Explanation:</span> Because nums[0] + nums[1] == 9, we return [0, 1].
            </div>
            
            <h3 className="text-white mt-6 mb-3">Constraints</h3>
            <ul className="text-gray-400 text-sm space-y-1">
              <li>2 ≤ nums.length ≤ 10⁴</li>
              <li>-10⁹ ≤ nums[i] ≤ 10⁹</li>
              <li>-10⁹ ≤ target ≤ 10⁹</li>
            </ul>
          </div>
          
          {/* Hint Section */}
          {hint && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-6 p-4 bg-yellow-500/10 border border-yellow-500/30 rounded-lg"
            >
              <div className="flex items-center gap-2 text-yellow-400 mb-2">
                <LightBulbIcon className="w-5 h-5" />
                <span className="font-medium">Hint</span>
              </div>
              <p className="text-gray-300 text-sm">{hint}</p>
            </motion.div>
          )}
          
          <button
            onClick={handleGetHint}
            className="btn-ghost mt-4 text-yellow-400"
            disabled={!isPlaying}
          >
            <LightBulbIcon className="w-5 h-5" />
            Get Hint (-10 XP)
          </button>
        </div>

        {/* Code Editor */}
        <div className="flex flex-col gap-4 min-h-0">
          {/* Editor */}
          <div className="card flex-1 overflow-hidden">
            <div className="flex items-center justify-between p-3 border-b border-gray-700">
              <span className="text-sm text-gray-400">Python 3.11</span>
              <button onClick={handleReset} className="btn-ghost btn-sm">
                <ArrowPathIcon className="w-4 h-4" />
                Reset
              </button>
            </div>
            <Editor
              height="100%"
              defaultLanguage="python"
              theme="vs-dark"
              value={code}
              onChange={(value) => setCode(value || '')}
              options={{
                fontSize: 14,
                fontFamily: 'JetBrains Mono, monospace',
                minimap: { enabled: false },
                scrollBeyondLastLine: false,
                padding: { top: 16 },
              }}
            />
          </div>

          {/* Output */}
          <div className="card h-40 overflow-hidden">
            <div className="flex items-center justify-between p-3 border-b border-gray-700">
              <span className="text-sm text-gray-400">Output</span>
            </div>
            <div className="p-4 font-mono text-sm overflow-auto h-[calc(100%-3rem)]">
              {output ? (
                <pre className="text-gray-300 whitespace-pre-wrap">{output}</pre>
              ) : (
                <span className="text-gray-500">Run your code to see output...</span>
              )}
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-3">
            <button
              onClick={handleRunCode}
              className="btn-secondary flex-1"
              disabled={isLoading}
            >
              <PlayIcon className="w-5 h-5" />
              Run Code
            </button>
            <button
              onClick={handleSubmit}
              className="btn-primary flex-1"
              disabled={isLoading}
            >
              <CheckCircleIcon className="w-5 h-5" />
              Submit
            </button>
          </div>
        </div>
      </div>

      {/* Result Modal */}
      {lastResult && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4"
        >
          <motion.div
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            className="card max-w-md w-full p-8 text-center"
          >
            {lastResult.success ? (
              <>
                <span className="text-6xl mb-4 block">🎉</span>
                <h2 className="text-2xl font-bold text-white mb-2">
                  Challenge Complete!
                </h2>
              </>
            ) : (
              <>
                <span className="text-6xl mb-4 block">😅</span>
                <h2 className="text-2xl font-bold text-white mb-2">
                  Not Quite!
                </h2>
              </>
            )}
            
            <p className="text-gray-400 mb-6">
              {lastResult.success
                ? 'Great job! You solved the challenge.'
                : 'Some tests didn\'t pass. Keep trying!'}
            </p>
            
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="p-3 bg-gray-900 rounded-lg">
                <p className="text-2xl font-bold text-game-xp">
                  +{lastResult.total_xp}
                </p>
                <p className="text-xs text-gray-500">XP Earned</p>
              </div>
              <div className="p-3 bg-gray-900 rounded-lg">
                <p className="text-2xl font-bold text-white">
                  {formatTime(lastResult.time_taken)}
                </p>
                <p className="text-xs text-gray-500">Time</p>
              </div>
              <div className="p-3 bg-gray-900 rounded-lg">
                <p className="text-2xl font-bold text-primary-400">
                  {lastResult.score}%
                </p>
                <p className="text-xs text-gray-500">Score</p>
              </div>
            </div>
            
            <div className="flex gap-3">
              <button
                onClick={() => navigate('/games')}
                className="btn-secondary flex-1"
              >
                Back to Games
              </button>
              <button
                onClick={() => {
                  handleReset()
                  endGame()
                }}
                className="btn-primary flex-1"
              >
                Try Again
              </button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </div>
  )
}
