import { apiGet } from './api.js'
import { redirectToLoginIfNoToken } from './guards.js'

function renderActivity(act){
  const card = document.createElement('div')
  card.className = 'col-12'
  const body = document.createElement('div')
  body.className = 'card activity-card'
  const inner = document.createElement('div')
  inner.className = 'card-body d-flex'

  const actorImg = document.createElement('img')
  actorImg.src = act.actor_profile_picture || 'https://via.placeholder.com/48'
  actorImg.width = 48
  actorImg.height = 48
  actorImg.className = 'rounded-circle me-3'
  actorImg.style.objectFit = 'cover'
  actorImg.style.cursor = 'pointer'
  actorImg.addEventListener('click', ()=> window.location.href = `user_profile.html?id=${act.actor?.id}`)

  const content = document.createElement('div')
  content.className = 'flex-grow-1'
  const actorName = act.actor?.username || act.actor_display_name || 'Someone'
  let text = ''
  if (act.action === 'post_created') text = `${actorName} created a post`
  else if (act.action === 'followed') text = `${actorName} followed ${act.target_user?.username || ''}`
  else if (act.action === 'liked_post') text = `${actorName} liked ${act.target_user?.username || ''}'s post`
  else text = `${actorName} ${act.action}`

  const title = document.createElement('div')
  title.innerHTML = `<a href="user_profile.html?id=${act.actor?.id}" class="fw-bold text-dark me-2">${actorName}</a> ${text.replace(actorName+' ', '')}`
  const time = document.createElement('div')
  time.className = 'text-muted small mt-1'
  time.textContent = new Date(act.created_at).toLocaleString()

  content.appendChild(title)
  content.appendChild(time)

  inner.appendChild(actorImg)
  inner.appendChild(content)
  body.appendChild(inner)
  card.appendChild(body)
  return card
}

async function loadFeed(){
  redirectToLoginIfNoToken()
  const list = document.getElementById('feed-list')
  const alerts = document.getElementById('alerts')
    try {
      list.innerHTML = '<p>Loading...</p>'
      const data = await apiGet('/activity/')
      if (!data || data.length === 0) {
        list.innerHTML = '<div class="col-12"><div class="alert alert-secondary">No activities yet</div></div>'
        return
      }
      data.forEach(act => list.appendChild(renderActivity(act)))
    } catch (err) {
      alerts.innerHTML = '<div class="alert alert-danger">Unable to load</div>'
    }
}

if (document.getElementById('feed-list')){
  document.addEventListener('DOMContentLoaded', async () => {
    redirectToLoginIfNoToken()
    await loadFeed()
  })
}
