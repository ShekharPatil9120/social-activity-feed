import { apiGet, apiPost, apiRequest, apiUpload } from './api.js'
import { renderPostCard } from './post.js'
import { redirectToLoginIfNoToken, getToken } from './guards.js'

function showAlert(container, message, type='success'){
  if (!container) return
  container.innerHTML = `<div class="alert alert-${type} alert-dismissible" role="alert">${message}<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>`
}

function decodeJwt(token){
  if (!token) return null
  try{
    const parts = token.split('.')
    if (parts.length < 2) return null
    const payload = parts[1]
    // Base64url decode
    const b64 = payload.replace(/-/g, '+').replace(/_/g, '/')
    const json = decodeURIComponent(atob(b64).split('').map(function(c){
      return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2)
    }).join(''))
    return JSON.parse(json)
  }catch(e){
    return null
  }
}

function getCurrentUserId(){
  const token = getToken()
  if (!token) return null
  const payload = decodeJwt(token)
  if (!payload) return null
  return payload.user_id ? Number(payload.user_id) : (payload.user ? Number(payload.user) : null)
}

function getUserIdFromUrl(){
  const params = new URLSearchParams(window.location.search)
  const id = params.get('id') || (window.location.pathname.match(/(\d+)$/) || [null, null])[1]
  return id ? Number(id) : null
}

async function loadProfile(){
  const id = getUserIdFromUrl()
  const alerts = document.getElementById('alerts')
  const postsList = document.getElementById('posts-list')
  const followBtn = document.getElementById('follow-btn')
  const blockBtn = document.getElementById('block-btn')

  try{
    let data = null
    if (id){
      data = await apiGet(`/users/${id}/profile/`)
    } else {
      // if no id in URL assume viewing someone's page without id -> show error
      showAlert(alerts, 'No user id provided', 'danger')
      return
    }

    // populate profile fields - support both user_ and my_ prefixes
    const prefix = document.getElementById('user-fullname') ? 'user' : (document.getElementById('my-fullname') ? 'my' : null)
    if (prefix){
      const nameEl = document.getElementById(prefix + '-fullname')
      const usernameEl = document.getElementById((prefix === 'user' ? 'user-username' : 'my-username'))
      const bioEl = document.getElementById((prefix === 'user' ? 'user-bio' : 'my-bio'))
      const photoEl = document.getElementById((prefix === 'user' ? 'user-photo' : 'my-photo'))
      if (nameEl) nameEl.textContent = data.full_name || data.username || data.id
      if (usernameEl) usernameEl.textContent = data.username || ''
      if (bioEl) bioEl.textContent = data.bio || ''
      if (photoEl) photoEl.src = data.profile_picture || 'https://via.placeholder.com/96'
    }

    // render posts
    if (postsList){
      postsList.innerHTML = ''
      ;(data.posts || []).forEach(p => postsList.appendChild(renderPostCard(p)))
    }

    // show/hide follow & block based on whether viewing self
    const currentUserId = getCurrentUserId()
    const viewedId = data.id
    if (followBtn && blockBtn){
      if (currentUserId && currentUserId === Number(viewedId)){
        followBtn.style.display = 'none'
        blockBtn.style.display = 'none'
      } else {
        followBtn.style.display = ''
        blockBtn.style.display = ''
      }
    }

  }catch(err){
    showAlert(alerts, err.data || err.message || 'Unable to load profile', 'danger')
  }
}

document.addEventListener('DOMContentLoaded', ()=>{
  redirectToLoginIfNoToken()

  // If viewing another user's profile page
  if (document.getElementById('user-fullname')) loadProfile()

  // If viewing my profile page
  if (document.getElementById('my-fullname')) loadMyProfile()

  // follow and block handlers
  const followBtn = document.getElementById('follow-btn')
  if (followBtn){
    followBtn.addEventListener('click', async ()=>{
      const id = getUserIdFromUrl()
      const alerts = document.getElementById('alerts')
      if (!id) { showAlert(alerts, 'No user id provided', 'danger'); return }
      try{
        await apiPost(`/users/${id}/follow/`)
        showAlert(alerts, 'Followed', 'success')
        // update button state
        followBtn.textContent = 'Following'
        followBtn.classList.remove('btn-primary')
        followBtn.classList.add('btn-outline-primary')
      }catch(err){
        showAlert(alerts, err.data || err.message || 'Unable to follow', 'danger')
      }
    })
  }

  const blockBtn = document.getElementById('block-btn')
  if (blockBtn){
    blockBtn.addEventListener('click', async ()=>{
      const id = getUserIdFromUrl()
      const alerts = document.getElementById('alerts')
      if (!id) { showAlert(alerts, 'No user id provided', 'danger'); return }
      try{
        await apiPost(`/users/${id}/block/`)
        showAlert(alerts, 'Blocked', 'success')
        // update button state
        blockBtn.textContent = 'Blocked'
        blockBtn.disabled = true
      }catch(err){
        showAlert(alerts, err.data || err.message || 'Unable to block', 'danger')
      }
    })
  }

  // Update profile form handler (update_profile.html)
  const updateForm = document.getElementById('update-profile-form')
  if (updateForm){
    // populate current values
    (async ()=>{
      try{
        const me = await apiGet('/users/me/')
        document.getElementById('full_name').value = me.full_name || ''
        document.getElementById('bio').value = me.bio || ''
      }catch(e){ /* ignore */ }
    })()

    updateForm.addEventListener('submit', async (ev)=>{
      ev.preventDefault()
      const alerts = document.getElementById('alerts')
      const full_name = document.getElementById('full_name').value
      const bio = document.getElementById('bio').value
      try{
        await apiRequest('/users/me/update/', 'PUT', { full_name, bio })
        showAlert(alerts, 'Profile updated', 'success')
        // redirect back to my profile
        window.location.href = 'my_profile.html'
      }catch(err){
        showAlert(alerts, err.data || err.message || 'Unable to update', 'danger')
      }
    })
  }

  // Upload picture handler (upload_picture.html)
  const uploadForm = document.getElementById('upload-picture-form')
  if (uploadForm){
    uploadForm.addEventListener('submit', async (ev)=>{
      ev.preventDefault()
      const alerts = document.getElementById('alerts')
      const input = document.getElementById('picture')
      if (!input || !input.files || input.files.length === 0){
        showAlert(alerts, 'No file selected', 'danger')
        return
      }
      const form = new FormData()
      form.append('picture', input.files[0])
      try{
        await apiUpload('/users/me/upload-picture/', form)
        showAlert(alerts, 'Picture uploaded', 'success')
        window.location.href = 'my_profile.html'
      }catch(err){
        showAlert(alerts, err.data || err.message || 'Unable to upload', 'danger')
      }
    })
  }
})

// helper to load own profile when on my_profile.html
async function loadMyProfile(){
  const alerts = document.getElementById('alerts')
  try{
    const data = await apiGet('/users/me/')
    // populate my_ prefixed fields
    const nameEl = document.getElementById('my-fullname')
    const usernameEl = document.getElementById('my-username')
    const bioEl = document.getElementById('my-bio')
    const photoEl = document.getElementById('my-photo')
    if (nameEl) nameEl.textContent = data.full_name || data.username || data.id
    if (usernameEl) usernameEl.textContent = data.username || ''
    if (bioEl) bioEl.textContent = data.bio || ''
    if (photoEl) photoEl.src = data.profile_picture || 'https://via.placeholder.com/96'

    const postsList = document.getElementById('posts-list')
    if (postsList){
      postsList.innerHTML = ''
      ;(data.posts || []).forEach(p => postsList.appendChild(renderPostCard(p)))
    }
  }catch(err){
    showAlert(alerts, err.data || err.message || 'Unable to load profile', 'danger')
  }
}

export { loadProfile }
