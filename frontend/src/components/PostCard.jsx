import React, { useState } from 'react'
import { likePost } from '../api/api'
import toast from 'react-hot-toast'

export default function PostCard({ post, onLike }) {
  const [loading, setLoading] = useState(false)

  const handleLike = async () => {
    setLoading(true)
    try {
      await likePost(post.id)
      toast.success('Liked')
      onLike && onLike(post.id)
    } catch (err) {
      toast.error('Unable to like')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="bg-white p-4 rounded shadow-sm">
      <div className="flex items-center justify-between">
        <div>
          <div className="font-semibold">{post.author.username}</div>
          <div className="text-xs text-gray-500">{new Date(post.created_at).toLocaleString()}</div>
        </div>
        <div className="text-sm text-gray-600">{post.likes_count} likes</div>
      </div>
      <div className="mt-3">{post.content}</div>
      <div className="mt-3">
        <button onClick={handleLike} disabled={loading} className="text-sm text-blue-600">Like</button>
      </div>
    </div>
  )
}
