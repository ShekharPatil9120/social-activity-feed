import { apiPost, apiGet } from './api.js'
import { redirectToLoginIfNoToken } from './guards.js'

function showAlert(container, message, type='success'){
  if (!container) return
  container.innerHTML = `<div class="alert alert-${type} alert-dismissible" role="alert">${message}<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>`
}

// exported wrapper to create a post
export async function createPost(data){
  return apiPost('/posts/', data)
}

// load posts (returns array of posts)
export async function loadPosts(){
  return apiGet('/posts/')
}

// like button rendered in profile posts
export async function likePost(id, container){
  try{
    await apiPost(`/posts/${id}/like/`)
    showAlert(container, 'Liked', 'success')
  }catch(err){
    showAlert(container, err.data || 'Unable to like', 'danger')
  }
}

// helper to render post card for profile page
export function renderPostCard(post){
  const col = document.createElement('div')
  col.className = 'col-12'
  const card = document.createElement('div')
  card.className = 'card post-card'
  const body = document.createElement('div')
  body.className = 'card-body'

  const authorImg = `<img src="${post.author_profile_picture || 'https://via.placeholder.com/48'}" width="48" height="48" class="rounded-circle me-2" style="object-fit:cover;cursor:pointer" onclick="window.location.href='user_profile.html?id=${post.author?.id}'"/>`

  body.innerHTML = `
    <div class="d-flex justify-content-between">
      <div class="d-flex align-items-center"><div>${authorImg}</div><div><strong><a href="user_profile.html?id=${post.author?.id}" class="text-dark">${post.author?.username || 'User'}</a></strong><div class="small text-muted">${new Date(post.created_at).toLocaleString()}</div></div></div>
      <div>${post.likes_count || 0} likes</div>
    </div>
    <div class="mt-2">${post.content}</div>
    <div class="mt-2"><button class="btn btn-sm btn-link like-btn" data-id="${post.id}">Like</button></div>
  `
  card.appendChild(body)
  col.appendChild(card)
  return col
}

// DOM init: attach handlers when DOM loads and ensure token exists
document.addEventListener('DOMContentLoaded', ()=>{
  redirectToLoginIfNoToken()

  // create post form
  const createForm = document.getElementById('create-post-form')
  if (createForm){
    createForm.addEventListener('submit', async (e)=>{
      e.preventDefault()
      const alerts = document.getElementById('alerts')
      const content = document.getElementById('content').value
      try{
        await createPost({ content })
        showAlert(alerts, 'Post created', 'success')
        document.getElementById('content').value = ''
      }catch(err){
        showAlert(alerts, err.data || 'Unable to create post', 'danger')
      }
    })
  }

  // attach like handlers for profile page (event delegation)
  const postsList = document.getElementById('posts-list')
  if (postsList){
    postsList.addEventListener('click', async (e)=>{
      if (e.target.matches('.like-btn')){
        const id = e.target.dataset.id
        const container = document.getElementById('alerts')
        await likePost(id, container)
      }
    })
  }
})
