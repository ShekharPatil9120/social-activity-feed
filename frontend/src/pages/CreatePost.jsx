import React, { useState } from 'react'
import { createPost } from '../api/api'
import toast from 'react-hot-toast'

export default function CreatePost() {
  const [content, setContent] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try{
      await createPost({ content })
      toast.success('Post created')
      setContent('')
    }catch(err){
      toast.error('Unable to create post')
    }finally{
      setLoading(false)
    }
  }

  return (
    <div className="max-w-md mx-auto mt-10">
      <h2 className="text-2xl font-bold mb-4">Create Post</h2>
      <form onSubmit={handleSubmit} className="bg-white p-4 rounded shadow-sm">
        <textarea value={content} onChange={(e)=>setContent(e.target.value)} className="w-full p-2 border rounded h-28" />
        <div className="mt-3 flex justify-end">
          <button disabled={loading} className="bg-blue-600 text-white px-4 py-2 rounded">{loading ? 'Posting...' : 'Post'}</button>
        </div>
      </form>
    </div>
  )
}
