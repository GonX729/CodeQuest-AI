import { create } from 'zustand'
import type { GameSession, GameMode, GameResult } from '../types'
import { api } from '../api/client'

interface GameState {
  // Current game state
  activeSession: GameSession | null
  currentGameMode: GameMode | null
  isPlaying: boolean
  isPaused: boolean
  
  // Game modes list
  gameModes: GameMode[]
  
  // Results
  lastResult: GameResult | null
  
  // Loading states
  isLoading: boolean
  error: string | null
  
  // Actions
  fetchGameModes: () => Promise<void>
  startGame: (gameMode: string, challengeId: string, options?: Record<string, any>) => Promise<void>
  performAction: (action: string, data?: Record<string, any>) => Promise<any>
  submitSolution: (code: string) => Promise<GameResult>
  getHint: (hintIndex: number) => Promise<string | null>
  pauseGame: () => void
  resumeGame: () => void
  endGame: () => Promise<void>
  clearError: () => void
}

export const useGameStore = create<GameState>()((set, get) => ({
  activeSession: null,
  currentGameMode: null,
  isPlaying: false,
  isPaused: false,
  gameModes: [],
  lastResult: null,
  isLoading: false,
  error: null,
  
  fetchGameModes: async () => {
    set({ isLoading: true, error: null })
    
    try {
      const response = await api.get('/api/v1/games/modes')
      set({ gameModes: response.data.modes, isLoading: false })
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to fetch game modes',
        isLoading: false,
      })
    }
  },
  
  startGame: async (gameMode: string, challengeId: string, options = {}) => {
    set({ isLoading: true, error: null })
    
    try {
      const response = await api.post('/api/v1/games/start', {
        game_mode: gameMode,
        challenge_id: challengeId,
        options,
      })
      
      const session: GameSession = {
        id: response.data.data.session_id,
        game_mode: gameMode,
        challenge_id: challengeId,
        status: response.data.data.status,
        score: 0,
        time_elapsed: 0,
        time_remaining: response.data.data.time_limit,
        attempts: 0,
        hints_used: 0,
      }
      
      const currentMode = get().gameModes.find(m => m.id === gameMode) || null
      
      set({
        activeSession: session,
        currentGameMode: currentMode,
        isPlaying: true,
        isPaused: false,
        isLoading: false,
      })
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to start game',
        isLoading: false,
      })
      throw error
    }
  },
  
  performAction: async (action: string, data = {}) => {
    const { activeSession } = get()
    
    if (!activeSession) {
      throw new Error('No active game session')
    }
    
    try {
      const response = await api.post(`/api/v1/games/${activeSession.id}/action`, {
        action,
        data,
      })
      
      return response.data.data
    } catch (error: any) {
      set({ error: error.response?.data?.detail || 'Action failed' })
      throw error
    }
  },
  
  submitSolution: async (code: string) => {
    const { activeSession } = get()
    
    if (!activeSession) {
      throw new Error('No active game session')
    }
    
    set({ isLoading: true, error: null })
    
    try {
      const response = await api.post(`/api/v1/games/${activeSession.id}/submit`, {
        code,
      })
      
      const result: GameResult = response.data.data
      
      // Update session status
      set({
        activeSession: {
          ...activeSession,
          status: result.status as any,
          score: result.score,
          attempts: result.attempts,
          hints_used: result.hints_used,
        },
        lastResult: result,
        isPlaying: result.status !== 'completed' && result.status !== 'failed',
        isLoading: false,
      })
      
      return result
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Submission failed',
        isLoading: false,
      })
      throw error
    }
  },
  
  getHint: async (hintIndex: number) => {
    const { activeSession } = get()
    
    if (!activeSession) {
      return null
    }
    
    try {
      const response = await api.get(`/api/v1/games/${activeSession.id}/hint`, {
        params: { hint_index: hintIndex },
      })
      
      // Update hints used count
      set({
        activeSession: {
          ...activeSession,
          hints_used: response.data.hints_used,
        },
      })
      
      return response.data.hint
    } catch (error) {
      return null
    }
  },
  
  pauseGame: () => {
    set({ isPaused: true })
  },
  
  resumeGame: () => {
    set({ isPaused: false })
  },
  
  endGame: async () => {
    const { activeSession } = get()
    
    if (activeSession) {
      try {
        await api.delete(`/api/v1/games/${activeSession.id}`)
      } catch (error) {
        // Ignore cleanup errors
      }
    }
    
    set({
      activeSession: null,
      currentGameMode: null,
      isPlaying: false,
      isPaused: false,
    })
  },
  
  clearError: () => set({ error: null }),
}))
