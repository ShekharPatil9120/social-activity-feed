import React from 'react'
import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Login from './pages/Login'
import Signup from './pages/Signup'
import Home from './pages/Home'
import CreatePost from './pages/CreatePost'
import Profile from './pages/Profile'
import ProtectedRoute from './components/ProtectedRoute'
import { Toaster } from 'react-hot-toast'

export default function App(){
  return (
    <div className="min-h-screen">
      <Navbar />
      <div className="p-4">
        <Routes>
          <Route path="/login" element={<Login/>} />
          <Route path="/signup" element={<Signup/>} />
          <Route path="/" element={<ProtectedRoute><Home/></ProtectedRoute>} />
          <Route path="/create" element={<ProtectedRoute><CreatePost/></ProtectedRoute>} />
          <Route path="/users/:id" element={<ProtectedRoute><Profile/></ProtectedRoute>} />
        </Routes>
      </div>
      <Toaster position="top-right" />
    </div>
  )
}
