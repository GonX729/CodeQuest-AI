import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './stores/authStore'

// Layouts
import MainLayout from './components/layout/MainLayout'
import AuthLayout from './components/layout/AuthLayout'

// Pages
import HomePage from './pages/HomePage'
import LoginPage from './pages/auth/LoginPage'
import RegisterPage from './pages/auth/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import GameModesPage from './pages/GameModesPage'
import ChallengePage from './pages/ChallengePage'
import LeaderboardPage from './pages/LeaderboardPage'
import ProfilePage from './pages/ProfilePage'
import SettingsPage from './pages/SettingsPage'
import NotFoundPage from './pages/NotFoundPage'

// Learning pages (lazy load)
import { lazy, Suspense } from 'react'

const CoursesPage = lazy(() => import('./pages/learning/CoursesPage'))
const CourseDetailPage = lazy(() => import('./pages/learning/CourseDetailPage'))
const LessonPage = lazy(() => import('./pages/learning/LessonPage'))
const AdminCoursesPage = lazy(() => import('./pages/admin/AdminCoursesPage'))
const AdminCourseEditorPage = lazy(() => import('./pages/admin/AdminCourseEditorPage'))

// Loading component
const PageLoader = () => (
  <div className="flex items-center justify-center min-h-screen">
    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
  </div>
)

// Protected route wrapper
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated } = useAuthStore()
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  
  return <>{children}</>
}

// Public route wrapper (redirects authenticated users)
const PublicRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated } = useAuthStore()
  
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }
  
  return <>{children}</>
}

function App() {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/" element={<HomePage />} />
      
      {/* Auth routes */}
      <Route element={<AuthLayout />}>
        <Route
          path="/login"
          element={
            <PublicRoute>
              <LoginPage />
            </PublicRoute>
          }
        />
        <Route
          path="/register"
          element={
            <PublicRoute>
              <RegisterPage />
            </PublicRoute>
          }
        />
      </Route>
      
      {/* Protected routes */}
      <Route
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/games" element={<GameModesPage />} />
        <Route path="/challenge/:id" element={<ChallengePage />} />
        <Route path="/leaderboard" element={<LeaderboardPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/profile/:userId" element={<ProfilePage />} />
        <Route path="/settings" element={<SettingsPage />} />
        
        {/* Learning routes */}
        <Route path="/courses" element={<Suspense fallback={<PageLoader />}><CoursesPage /></Suspense>} />
        <Route path="/courses/:slug" element={<Suspense fallback={<PageLoader />}><CourseDetailPage /></Suspense>} />
        <Route path="/lessons/:lessonId" element={<Suspense fallback={<PageLoader />}><LessonPage /></Suspense>} />
        
        {/* Admin routes */}
        <Route path="/admin/courses" element={<Suspense fallback={<PageLoader />}><AdminCoursesPage /></Suspense>} />
        <Route path="/admin/courses/new" element={<Suspense fallback={<PageLoader />}><AdminCourseEditorPage /></Suspense>} />
        <Route path="/admin/courses/:courseId/edit" element={<Suspense fallback={<PageLoader />}><AdminCourseEditorPage /></Suspense>} />
      </Route>
      
      {/* 404 */}
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}

export default App
