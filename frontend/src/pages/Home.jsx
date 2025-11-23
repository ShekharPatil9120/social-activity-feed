import React, { useEffect, useState } from 'react'
import { fetchActivities } from '../api/api'
import ActivityCard from '../components/ActivityCard'
import toast from 'react-hot-toast'

export default function Home() {
  const [activities, setActivities] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(()=>{
    const load = async ()=>{
      setLoading(true)
      try{
        const resp = await fetchActivities()
        setActivities(resp.data)
      }catch(err){
        toast.error('Unable to load feed')
      }finally{
        setLoading(false)
      }
    }
    load()
  },[])

  return (
    <div className="max-w-4xl mx-auto mt-6 space-y-4">
      <h1 className="text-xl font-bold">Activity Feed</h1>
      {loading ? <div>Loading...</div> : (
        <div className="space-y-3">
          {activities.map(act => <ActivityCard key={act.id} activity={act} />)}
        </div>
      )}
    </div>
  )
}
