/**
 * CodeQuest AI - Type Definitions
 */

// User types
export interface User {
  id: string
  email: string
  username: string
  avatar_url?: string
  created_at: string
  profile?: UserProfile
}

export interface UserProfile {
  user_id: string
  display_name?: string
  bio?: string
  xp: number
  level: number
  rank?: string
  elo_rating: number
  current_streak: number
  max_streak: number
  total_challenges_completed: number
  badges: Badge[]
  preferred_language: string
  preferred_difficulty: string
  learning_goals: string[]
}

export interface Badge {
  id: string
  name: string
  description: string
  icon: string
  rarity: 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary'
  earned_at?: string
}

// Challenge types
export interface Challenge {
  id: string
  title: string
  description: string
  difficulty: 'beginner' | 'easy' | 'medium' | 'hard' | 'expert'
  category: string
  topic: string
  language: string
  starter_code?: string
  solution_template?: string
  test_cases: TestCase[]
  hints: string[]
  xp_reward: number
  time_limit?: number
  tags: string[]
}

export interface TestCase {
  id: string
  input: string
  expected_output: string
  is_hidden: boolean
}

// Game mode types
export interface GameMode {
  id: string
  name: string
  description: string
  icon: string
  difficulty_range: string
  avg_time: string
}

export interface GameSession {
  id: string
  game_mode: string
  challenge_id: string
  status: 'waiting' | 'in_progress' | 'completed' | 'failed' | 'timeout'
  score: number
  time_elapsed: number
  time_remaining?: number
  attempts: number
  hints_used: number
}

export interface GameResult {
  success: boolean
  status: string
  score: number
  max_score: number
  score_percentage: number
  xp_earned: number
  bonus_xp: number
  total_xp: number
  time_taken: number
  attempts: number
  hints_used: number
  breakdown: Record<string, any>
}

// Submission types
export interface Submission {
  id: string
  user_id: string
  challenge_id: string
  code: string
  language: string
  status: 'pending' | 'running' | 'passed' | 'failed' | 'error'
  score: number
  execution_time?: number
  memory_used?: number
  test_results: TestResult[]
  feedback?: SubmissionFeedback
  submitted_at: string
}

export interface TestResult {
  test_id: string
  passed: boolean
  actual_output?: string
  expected_output?: string
  error?: string
  execution_time?: number
}

export interface SubmissionFeedback {
  overall_feedback: string
  code_quality_score: number
  efficiency_score: number
  correctness_score: number
  suggestions: string[]
  concepts_to_review: string[]
}

// Leaderboard types
export interface LeaderboardEntry {
  rank: number
  user_id: string
  username: string
  avatar_url?: string
  score: number
  xp: number
  level: number
  challenges_completed: number
  elo_rating?: number
}

export interface Leaderboard {
  type: 'global' | 'weekly' | 'daily' | 'friends'
  game_mode?: string
  entries: LeaderboardEntry[]
  user_rank?: number
  total_participants: number
  last_updated: string
}

// API response types
export interface ApiResponse<T> {
  success: boolean
  data?: T
  message?: string
  error?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// Auth types
export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  email: string
  username: string
  password: string
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
}

// WebSocket message types
export interface WSMessage {
  type: string
  data: Record<string, any>
  timestamp: string
}

// Match types (for PvP)
export interface Match {
  id: string
  game_mode: string
  players: MatchPlayer[]
  status: 'waiting' | 'countdown' | 'active' | 'judging' | 'completed'
  current_round: number
  winner_id?: string
  created_at: string
}

export interface MatchPlayer {
  user_id: string
  username: string
  avatar_url?: string
  elo_rating: number
  rounds_won: number
  ready: boolean
  has_submitted: boolean
}

// Notification types
export interface Notification {
  id: string
  type: 'achievement' | 'challenge' | 'match' | 'friend' | 'system'
  title: string
  message: string
  read: boolean
  created_at: string
  data?: Record<string, any>
}

// ==================== Learning Content Types ====================

export interface Course {
  id: string
  title: string
  slug: string
  description: string
  short_description: string
  category: string
  tags: string[]
  difficulty: 'beginner' | 'easy' | 'intermediate' | 'advanced' | 'expert'
  language: string
  thumbnail_url?: string
  banner_url?: string
  author_id: string
  author_name: string
  prerequisites: string[]
  estimated_duration_hours: number
  total_xp_reward: number
  status: 'draft' | 'published' | 'archived'
  published_at?: string
  last_updated_at: string
  order: number
  is_featured: boolean
  modules_count: number
  lessons_count: number
  enrollments_count: number
  completions_count: number
  average_rating: number
  ratings_count: number
  certificate_enabled: boolean
  created_at: string
}

export interface Module {
  id: string
  course_id: string
  title: string
  slug: string
  description?: string
  summary?: string
  estimated_duration_minutes: number
  xp_reward: number
  status: 'draft' | 'published' | 'archived'
  published_at?: string
  order: number
  lessons_count: number
  completions_count: number
  created_at: string
}

export interface Lesson {
  id: string
  module_id: string
  course_id: string
  title: string
  slug: string
  description?: string
  mdx_content: string
  content_blocks: ContentBlock[]
  video_url?: string
  resources: ResourceLink[]
  quiz?: Quiz
  duration_minutes: number
  xp_reward: number
  prerequisites: string[]
  version: number
  status: 'draft' | 'published' | 'archived'
  published_at?: string
  order: number
  views_count: number
  completions_count: number
  average_rating: number
  created_at: string
}

export interface ContentBlock {
  id: string
  block_type: 'text' | 'code' | 'video' | 'image' | 'exercise'
  content: string
  language?: string
  metadata: Record<string, any>
  order: number
}

export interface ResourceLink {
  title: string
  url: string
  type: 'video' | 'article' | 'documentation' | 'tutorial' | 'other'
}

export interface Quiz {
  id: string
  title: string
  description?: string
  questions: QuizQuestion[]
  passing_score: number
  time_limit_minutes?: number
  max_attempts: number
  shuffle_questions: boolean
  total_points: number
}

export interface QuizQuestion {
  id: string
  question_type: 'multiple_choice' | 'true_false' | 'code_eval' | 'short_answer'
  question_text: string
  code_snippet?: string
  options: string[]
  explanation?: string
  points: number
  order: number
}

export interface CourseEnrollment {
  id: string
  user_id: string
  course_id: string
  status: 'enrolled' | 'in_progress' | 'completed'
  progress_percentage: number
  modules_completed: number
  modules_total: number
  lessons_completed: number
  lessons_total: number
  total_time_spent_seconds: number
  enrolled_at: string
  started_at?: string
  completed_at?: string
  last_accessed_at: string
  total_xp_earned: number
  user_rating?: number
  user_review?: string
  rating_at?: string
  certificate_issued: boolean
  certificate_id?: string
  certificate_issued_at?: string
}

export interface LessonProgress {
  id: string
  user_id: string
  lesson_id: string
  module_id: string
  course_id: string
  status: 'not_started' | 'in_progress' | 'completed'
  progress_percentage: number
  quiz_attempts: number
  quiz_score?: number
  quiz_max_score?: number
  quiz_passed: boolean
  time_spent_seconds: number
  started_at?: string
  completed_at?: string
  last_accessed_at: string
  xp_earned: number
}

// ==================== Gamification Types ====================

export interface XPEvent {
  id: string
  user_id: string
  action_type: string
  xp_amount: number
  description: string
  reference_type?: string
  reference_id?: string
  metadata: Record<string, any>
  created_at: string
}

export interface BadgeDefinition {
  id: string
  key: string
  name: string
  description: string
  icon: string
  image_url?: string
  color: string
  category: 'achievement' | 'milestone' | 'streak' | 'mastery' | 'special'
  rarity: 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary'
  rule_type: 'manual' | 'auto' | 'trigger'
  rule_config: Record<string, any>
  times_awarded: number
  is_active: boolean
  is_secret: boolean
  created_at: string
}

export interface UserBadge {
  badge: BadgeDefinition
  awarded_at: string
  awarded_reason?: string
  is_showcased: boolean
}

export interface Streak {
  id: string
  user_id: string
  current_streak: number
  longest_streak: number
  last_activity_date?: string
  streak_started_date?: string
  freeze_count: number
  max_freezes: number
  milestones_achieved: number[]
  updated_at: string
}

export interface GamificationLeaderboard {
  id: string
  period: 'daily' | 'weekly' | 'monthly' | 'all_time'
  period_start: string
  period_end: string
  entries: GamificationLeaderboardEntry[]
  total_users: number
  computed_at: string
}

export interface GamificationLeaderboardEntry {
  user_id: string
  username: string
  display_name?: string
  avatar_url?: string
  xp: number
  level: number
  rank: number
}

export interface Certificate {
  id: string
  user_id: string
  course_id: string
  certificate_code: string
  full_name: string
  course_title: string
  issued_at: string
  issuer: string
  pdf_url?: string
  is_valid: boolean
  verified_count: number
}
