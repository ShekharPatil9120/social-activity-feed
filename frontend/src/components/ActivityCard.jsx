import React from 'react'

export default function ActivityCard({ activity }) {
  const actor = activity.actor?.username || 'Someone'
  const time = new Date(activity.created_at).toLocaleString()
  let text = ''
  if (activity.action === 'post_created') {
    text = `${actor} created a post`
  } else if (activity.action === 'followed') {
    text = `${actor} followed ${activity.target_user?.username || ''}`
  } else if (activity.action === 'liked_post') {
    text = `${actor} liked ${activity.target_user?.username || ''}'s post`
  } else if (activity.action === 'user_deleted') {
    text = `${actor} deleted a user`
  } else if (activity.action === 'post_deleted') {
    text = `${actor} deleted a post`
  } else if (activity.action === 'admin_created') {
    text = `${actor} created an admin`
  } else {
    text = `${actor} ${activity.action}`
  }

  return (
    <div className="bg-white p-3 rounded shadow-sm">
      <div className="text-sm text-gray-800">{text}</div>
      <div className="text-xs text-gray-500 mt-1">{time}</div>
    </div>
  )
}
