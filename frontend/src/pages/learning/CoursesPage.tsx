import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Course } from '../../types'
import axios from 'axios'

export default function CoursesPage() {
  const [courses, setCourses] = useState<Course[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState({
    category: '',
    difficulty: '',
    featured: false
  })

  useEffect(() => {
    fetchCourses()
  }, [filter])

  const fetchCourses = async () => {
    try {
      setLoading(true)
      const params = new URLSearchParams()
      if (filter.category) params.append('category', filter.category)
      if (filter.difficulty) params.append('difficulty', filter.difficulty)
      if (filter.featured) params.append('is_featured', 'true')
      
      const response = await axios.get(`/api/v1/content/courses?${params}`)
      setCourses(response.data.courses)
    } catch (error) {
      console.error('Error fetching courses:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Learning Paths</h1>
        <p className="text-gray-400">Master coding through structured courses and hands-on projects</p>
      </div>

      {/* Filters */}
      <div className="card mb-8 p-4">
        <div className="flex flex-wrap gap-4">
          <select
            value={filter.category}
            onChange={(e) => setFilter({ ...filter, category: e.target.value })}
            className="input"
          >
            <option value="">All Categories</option>
            <option value="web-development">Web Development</option>
            <option value="algorithms">Algorithms</option>
            <option value="data-structures">Data Structures</option>
            <option value="databases">Databases</option>
            <option value="machine-learning">Machine Learning</option>
          </select>

          <select
            value={filter.difficulty}
            onChange={(e) => setFilter({ ...filter, difficulty: e.target.value })}
            className="input"
          >
            <option value="">All Levels</option>
            <option value="beginner">Beginner</option>
            <option value="easy">Easy</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
            <option value="expert">Expert</option>
          </select>

          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={filter.featured}
              onChange={(e) => setFilter({ ...filter, featured: e.target.checked })}
              className="rounded"
            />
            <span>Featured Only</span>
          </label>
        </div>
      </div>

      {/* Courses Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="card p-6 animate-pulse">
              <div className="h-40 bg-gray-700 rounded mb-4"></div>
              <div className="h-6 bg-gray-700 rounded mb-2"></div>
              <div className="h-4 bg-gray-700 rounded w-2/3"></div>
            </div>
          ))}
        </div>
      ) : courses.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-xl text-gray-400">No courses found</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {courses.map((course) => (
            <Link
              key={course.id}
              to={`/courses/${course.slug}`}
              className="card-hover group"
            >
              {course.thumbnail_url && (
                <img
                  src={course.thumbnail_url}
                  alt={course.title}
                  className="w-full h-40 object-cover rounded-t-xl"
                />
              )}
              <div className="p-6">
                <div className="flex items-center gap-2 mb-3">
                  <span className={`badge badge-${course.difficulty}`}>
                    {course.difficulty}
                  </span>
                  <span className="text-sm text-gray-400">{course.language}</span>
                </div>
                
                <h3 className="text-xl font-bold mb-2 group-hover:text-primary-400 transition-colors">
                  {course.title}
                </h3>
                
                <p className="text-gray-400 text-sm mb-4 line-clamp-2">
                  {course.short_description}
                </p>
                
                <div className="flex items-center justify-between text-sm text-gray-400">
                  <span>⏱️ {course.estimated_duration_hours}h</span>
                  <span>⭐ {course.average_rating.toFixed(1)}</span>
                  <span>👥 {course.enrollments_count}</span>
                </div>
                
                <div className="mt-4 flex items-center justify-between">
                  <span className="text-primary-400 font-semibold">
                    +{course.total_xp_reward} XP
                  </span>
                  {course.certificate_enabled && (
                    <span className="text-xs text-accent-400">🎓 Certificate</span>
                  )}
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
