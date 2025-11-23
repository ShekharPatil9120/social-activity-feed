import React, { createContext, useContext, useState, useEffect } from 'react'
import * as api from '../api/api'
import toast from 'react-hot-toast'
import { useNavigate } from 'react-router-dom'

const AuthContext = createContext(null)

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    const userStr = localStorage.getItem('user')
    if (token && userStr) {
      setUser(JSON.parse(userStr))
    }
    setLoading(false)
  }, [])

  const login = async ({ username, password }) => {
    try {
      const resp = await api.login({ username, password })
      const data = resp.data
      localStorage.setItem('access_token', data.access)
      localStorage.setItem('refresh_token', data.refresh)
      // no user returned by simplejwt — call /users/me could be implemented; we'll set minimal info
      const userObj = { username }
      localStorage.setItem('user', JSON.stringify(userObj))
      setUser(userObj)
      toast.success('Logged in')
      navigate('/')
    } catch (err) {
      toast.error(err?.response?.data?.detail || 'Login failed')
      throw err
    }
  }

  const signup = async ({ username, email, password }) => {
    try {
      const resp = await api.register({ username, email, password })
      toast.success('Account created, please login')
      navigate('/login')
      return resp
    } catch (err) {
      toast.error('Signup failed')
      throw err
    }
  }

  const logout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
    setUser(null)
    navigate('/login')
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
