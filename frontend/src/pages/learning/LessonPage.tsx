import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { Lesson } from '../../types'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import rehypeHighlight from 'rehype-highlight'

export default function LessonPage() {
  const { lessonId } = useParams<{ lessonId: string }>()
  const [lesson, setLesson] = useState<Lesson | null>(null)
  const [loading, setLoading] = useState(true)
  const [completing, setCompleting] = useState(false)

  useEffect(() => {
    fetchLesson()
    startLesson()
  }, [lessonId])

  const fetchLesson = async () => {
    try {
      setLoading(true)
      const response = await axios.get(`/api/v1/content/lessons/${lessonId}`)
      setLesson(response.data)
    } catch (error) {
      console.error('Error fetching lesson:', error)
    } finally {
      setLoading(false)
    }
  }

  const startLesson = async () => {
    try {
      await axios.post(`/api/v1/content/lessons/${lessonId}/start`)
    } catch (error) {
      console.error('Error starting lesson:', error)
    }
  }

  const handleComplete = async () => {
    try {
      setCompleting(true)
      const response = await axios.post(`/api/v1/content/lessons/${lessonId}/complete`)
      alert(`Lesson completed! You earned ${response.data.xp_earned} XP!`)
    } catch (error) {
      console.error('Error completing lesson:', error)
    } finally {
      setCompleting(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  if (!lesson) {
    return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold">Lesson not found</h2>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">{lesson.title}</h1>
        {lesson.description && (
          <p className="text-gray-400">{lesson.description}</p>
        )}
        <div className="flex items-center gap-4 mt-4 text-sm text-gray-400">
          <span>⏱️ {lesson.duration_minutes} min</span>
          <span className="text-primary-400">+{lesson.xp_reward} XP</span>
          <span>👁️ {lesson.views_count} views</span>
        </div>
      </div>

      {lesson.video_url && (
        <div className="card p-4 mb-8">
          <div className="aspect-video">
            <iframe
              src={lesson.video_url}
              className="w-full h-full rounded"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowFullScreen
            ></iframe>
          </div>
        </div>
      )}

      <div className="card p-8 mb-8">
        <div className="prose prose-invert max-w-none">
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            rehypePlugins={[rehypeHighlight]}
          >
            {lesson.mdx_content}
          </ReactMarkdown>
        </div>
      </div>

      {lesson.resources && lesson.resources.length > 0 && (
        <div className="card p-6 mb-8">
          <h2 className="text-xl font-bold mb-4">Additional Resources</h2>
          <ul className="space-y-2">
            {lesson.resources.map((resource, index) => (
              <li key={index}>
                <a
                  href={resource.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-primary-400 hover:text-primary-300 flex items-center gap-2"
                >
                  <span>📎</span>
                  <span>{resource.title}</span>
                  <span className="text-xs text-gray-500">({resource.type})</span>
                </a>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="flex justify-between items-center">
        <button className="btn-secondary">
          ← Previous Lesson
        </button>
        <button
          onClick={handleComplete}
          disabled={completing}
          className="btn-primary"
        >
          {completing ? 'Completing...' : 'Mark as Complete →'}
        </button>
      </div>
    </div>
  )
}
