import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Course, Module } from '../../types'
import axios from 'axios'

export default function CourseDetailPage() {
  const { slug } = useParams<{ slug: string }>()
  const navigate = useNavigate()
  const [course, setCourse] = useState<Course | null>(null)
  const [modules, setModules] = useState<Module[]>([])
  const [loading, setLoading] = useState(true)
  const [enrolling, setEnrolling] = useState(false)
  const [enrolled, setEnrolled] = useState(false)

  useEffect(() => {
    fetchCourseData()
  }, [slug])

  const fetchCourseData = async () => {
    try {
      setLoading(true)
      const [courseRes, modulesRes] = await Promise.all([
        axios.get(`/api/v1/content/courses/slug/${slug}`),
        axios.get(`/api/v1/content/courses/slug/${slug}`).then(res => 
          axios.get(`/api/v1/content/courses/${res.data.id}/modules`)
        )
      ])
      
      setCourse(courseRes.data)
      setModules(modulesRes.data)
      
      // Check enrollment
      try {
        await axios.get(`/api/v1/content/courses/${courseRes.data.id}/enrollment`)
        setEnrolled(true)
      } catch {}
    } catch (error) {
      console.error('Error fetching course:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleEnroll = async () => {
    if (!course) return
    try {
      setEnrolling(true)
      await axios.post(`/api/v1/content/courses/${course.id}/enroll`)
      setEnrolled(true)
    } catch (error) {
      console.error('Error enrolling:', error)
    } finally {
      setEnrolling(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  if (!course) {
    return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold mb-4">Course not found</h2>
        <button onClick={() => navigate('/courses')} className="btn-primary">
          Browse Courses
        </button>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Hero Section */}
      {course.banner_url && (
        <div className="w-full h-64 mb-8 rounded-xl overflow-hidden">
          <img src={course.banner_url} alt={course.title} className="w-full h-full object-cover" />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Main Content */}
        <div className="lg:col-span-2">
          <div className="mb-6">
            <div className="flex items-center gap-3 mb-4">
              <span className={`badge badge-${course.difficulty}`}>{course.difficulty}</span>
              <span className="text-gray-400">{course.language}</span>
              {course.is_featured && <span className="badge badge-primary">⭐ Featured</span>}
            </div>
            
            <h1 className="text-4xl font-bold mb-4">{course.title}</h1>
            <p className="text-xl text-gray-300 mb-6">{course.short_description}</p>
            
            <div className="flex items-center gap-6 text-sm text-gray-400">
              <span>👤 By {course.author_name}</span>
              <span>⏱️ {course.estimated_duration_hours} hours</span>
              <span>📚 {course.modules_count} modules</span>
              <span>📖 {course.lessons_count} lessons</span>
            </div>
          </div>

          {/* Description */}
          <div className="card p-6 mb-8">
            <h2 className="text-2xl font-bold mb-4">About this course</h2>
            <p className="text-gray-300 whitespace-pre-wrap">{course.description}</p>
          </div>

          {/* Modules */}
          <div className="card p-6">
            <h2 className="text-2xl font-bold mb-4">Course Curriculum</h2>
            <div className="space-y-4">
              {modules.map((module, index) => (
                <div key={module.id} className="border border-gray-700 rounded-lg p-4">
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="text-lg font-semibold mb-2">
                        {index + 1}. {module.title}
                      </h3>
                      {module.description && (
                        <p className="text-gray-400 text-sm">{module.description}</p>
                      )}
                      <div className="flex items-center gap-4 mt-2 text-sm text-gray-400">
                        <span>📖 {module.lessons_count} lessons</span>
                        <span>⏱️ {module.estimated_duration_minutes} min</span>
                        <span className="text-primary-400">+{module.xp_reward} XP</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="lg:col-span-1">
          <div className="card p-6 sticky top-4">
            <div className="mb-6">
              <div className="text-3xl font-bold text-primary-400 mb-2">
                +{course.total_xp_reward} XP
              </div>
              <p className="text-gray-400">Total XP reward</p>
            </div>

            {!enrolled ? (
              <button
                onClick={handleEnroll}
                disabled={enrolling}
                className="btn-primary w-full mb-4"
              >
                {enrolling ? 'Enrolling...' : 'Enroll Now'}
              </button>
            ) : (
              <button
                onClick={() => navigate(`/courses/${slug}/learn`)}
                className="btn-primary w-full mb-4"
              >
                Continue Learning
              </button>
            )}

            <div className="space-y-4 text-sm">
              <div className="flex items-center gap-2">
                <span>⭐</span>
                <span>{course.average_rating.toFixed(1)} ({course.ratings_count} ratings)</span>
              </div>
              <div className="flex items-center gap-2">
                <span>👥</span>
                <span>{course.enrollments_count} students enrolled</span>
              </div>
              <div className="flex items-center gap-2">
                <span>✅</span>
                <span>{course.completions_count} completed</span>
              </div>
              {course.certificate_enabled && (
                <div className="flex items-center gap-2 text-accent-400">
                  <span>🎓</span>
                  <span>Certificate upon completion</span>
                </div>
              )}
            </div>

            {course.tags.length > 0 && (
              <div className="mt-6">
                <h3 className="font-semibold mb-2">Tags</h3>
                <div className="flex flex-wrap gap-2">
                  {course.tags.map((tag) => (
                    <span key={tag} className="badge badge-secondary">
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
