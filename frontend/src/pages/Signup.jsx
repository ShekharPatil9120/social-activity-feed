import React, { useState } from 'react'
import { useAuth } from '../context/AuthContext'

export default function Signup() {
  const { signup } = useAuth()
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await signup({ username, email, password })
    } catch (err) {
      // handled in context
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-md mx-auto mt-10">
      <h2 className="text-2xl font-bold mb-4">Signup</h2>
      <form onSubmit={handleSubmit} className="space-y-3 bg-white p-4 rounded shadow-sm">
        <input value={username} onChange={(e)=>setUsername(e.target.value)} placeholder="Username" className="w-full p-2 border rounded" />
        <input value={email} onChange={(e)=>setEmail(e.target.value)} placeholder="Email" className="w-full p-2 border rounded" />
        <input value={password} onChange={(e)=>setPassword(e.target.value)} placeholder="Password" type="password" className="w-full p-2 border rounded" />
        <button disabled={loading} className="w-full bg-green-600 text-white p-2 rounded">{loading ? 'Signing...' : 'Signup'}</button>
      </form>
    </div>
  )
}
