import React, { useEffect, useState } from 'react'
import { fetchPosts, followUser, blockUser } from '../api/api'
import PostCard from '../components/PostCard'
import toast from 'react-hot-toast'
import { useParams } from 'react-router-dom'

export default function Profile(){
  const { id } = useParams()
  const [posts, setPosts] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(()=>{
    const load = async ()=>{
      setLoading(true)
      try{
        const resp = await fetchPosts()
        // filter by author id
        const userPosts = resp.data.filter(p => p.author && p.author.id === Number(id))
        setPosts(userPosts)
      }catch(err){
        toast.error('Unable to load posts')
      }finally{
        setLoading(false)
      }
    }
    load()
  },[id])

  const handleFollow = async ()=>{
    try{
      await followUser(id)
      toast.success('Followed')
    }catch(err){
      toast.error('Unable to follow')
    }
  }

  const handleBlock = async ()=>{
    try{
      await blockUser(id)
      toast.success('Blocked')
    }catch(err){
      toast.error('Unable to block')
    }
  }

  return (
    <div className="max-w-4xl mx-auto mt-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold">User {id}</h2>
        <div className="space-x-2">
          <button onClick={handleFollow} className="text-sm text-blue-600">Follow</button>
          <button onClick={handleBlock} className="text-sm text-red-600">Block</button>
        </div>
      </div>

      <div className="space-y-3">
        {loading ? <div>Loading...</div> : posts.map(p => <PostCard key={p.id} post={p} />)}
      </div>
    </div>
  )
}
