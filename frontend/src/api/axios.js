import axios from 'axios'
import toast from 'react-hot-toast'

const API_BASE = process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000'

const instance = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
})

// attach token
instance.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// response interceptor (placeholder for refresh logic)
instance.interceptors.response.use(
  (res) => res,
  (error) => {
    const status = error?.response?.status
    if (status === 401) {
      // token expired or invalid — placeholder for refresh logic
      toast.error('Authentication error. Please login again.')
      // optional: redirect to login
    }
    return Promise.reject(error)
  }
)

export default instance
