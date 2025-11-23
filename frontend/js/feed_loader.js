import { apiGet } from './api.js'
import { redirectToLoginIfNoToken } from './guards.js'

function renderActivityCard(act){
  const div = document.createElement('div')
  div.className = 'col-12'
  const card = document.createElement('div')
  card.className = 'card'
  const body = document.createElement('div')
  body.className = 'card-body'

  const actor = act.actor?.username || 'Someone'
  let text = ''
  if (act.action === 'post_created') text = `${actor} created a post`
  else if (act.action === 'followed') text = `${actor} followed ${act.target_user?.username || ''}`
  else if (act.action === 'liked_post') text = `${actor} liked ${act.target_user?.username || ''}'s post`
  else text = `${actor} ${act.action}`

  body.innerHTML = `<div>${text}</div><div class="small text-muted mt-1">${new Date(act.created_at).toLocaleString()}</div>`
  card.appendChild(body)
  div.appendChild(card)
  return div
}

async function loadActivities(){
  const list = document.getElementById('feed-list')
  const alerts = document.getElementById('alerts')
  try{
    list.innerHTML = ''
    const data = await apiGet('/activity/')
    if (!Array.isArray(data) || data.length === 0){
      alerts.innerHTML = `<div class="alert alert-secondary">No activities found</div>`
      return
    }
    data.forEach(a => list.appendChild(renderActivityCard(a)))
  }catch(err){
    alerts.innerHTML = `<div class="alert alert-danger">Unable to load activities</div>`
  }
}

document.addEventListener('DOMContentLoaded', ()=>{
  redirectToLoginIfNoToken()

  // bind logout
  const btn = document.getElementById('logout-btn')
  if (btn) btn.addEventListener('click', ()=>{
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    window.location.href = 'login.html'
  })

  loadActivities()
})
