/// <reference types="vite/client" />
import axios from 'axios'
import { useAuthStore } from '../stores/authStore'

// Create axios instance
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Token is added via auth store on login/rehydration
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    
    // Handle 401 Unauthorized
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      try {
        // Try to refresh token
        await useAuthStore.getState().refreshToken()
        
        // Retry original request
        return api(originalRequest)
      } catch (refreshError) {
        // Refresh failed, logout
        useAuthStore.getState().logout()
        return Promise.reject(refreshError)
      }
    }
    
    return Promise.reject(error)
  }
)

// API helper functions
export const apiHelpers = {
  // Generic GET request
  get: async <T>(url: string, params?: Record<string, any>): Promise<T> => {
    const response = await api.get(url, { params })
    return response.data
  },
  
  // Generic POST request
  post: async <T>(url: string, data?: any): Promise<T> => {
    const response = await api.post(url, data)
    return response.data
  },
  
  // Generic PUT request
  put: async <T>(url: string, data?: any): Promise<T> => {
    const response = await api.put(url, data)
    return response.data
  },
  
  // Generic DELETE request
  delete: async <T>(url: string): Promise<T> => {
    const response = await api.delete(url)
    return response.data
  },
  
  // Upload file
  upload: async <T>(url: string, file: File, fieldName = 'file'): Promise<T> => {
    const formData = new FormData()
    formData.append(fieldName, file)
    
    const response = await api.post(url, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
}
