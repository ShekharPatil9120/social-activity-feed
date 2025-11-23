// auth.js - handles login, register, and token storage
import { apiPost } from './api.js'
import { redirectToFeedIfLoggedIn } from './guards.js'

function showAlert(container, message, type='danger'){
  if (!container) return
  container.innerHTML = `<div class="alert alert-${type} alert-dismissible" role="alert">${message}<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>`
}


document.addEventListener('DOMContentLoaded', ()=>{
  // Login form (login.html)
  const loginFormEl = document.getElementById('login-form')
  if (loginFormEl){
    // if user already has a token, stay on feed instead of showing login
    redirectToFeedIfLoggedIn()
    loginFormEl.addEventListener('submit', async (e)=>{
      e.preventDefault()
      const container = document.getElementById('alert-container')
      const email = document.getElementById('email').value.trim()
      const password = document.getElementById('password').value
      try{
        const data = await apiPost('/auth/login/', { username: email, password })
        if (data && data.access){
          localStorage.setItem('access_token', data.access)
          if (data.refresh) localStorage.setItem('refresh_token', data.refresh)
          window.location.href = 'feed.html'
        } else {
          showAlert(container, 'Login failed: invalid response')
        }
      }catch(err){
        showAlert(container, err.data?.detail || err.message || 'Login failed')
      }
    })
  }

  // Register form (register.html)
  const registerFormEl = document.getElementById('register-form')
  if (registerFormEl){
    // if user already logged in, redirect to feed
    redirectToFeedIfLoggedIn()
    registerFormEl.addEventListener('submit', async (e)=>{
      e.preventDefault()
      const container = document.getElementById('alert-container')
      const username = document.getElementById('username').value.trim()
      const email = document.getElementById('email').value.trim()
      const password = document.getElementById('password').value
      try{
        await apiPost('/auth/register/', { username, email, password })
        showAlert(container, 'Account created. Redirecting to login...', 'success')
        setTimeout(()=> window.location.href = 'login.html', 1000)
      }catch(err){
        showAlert(container, err.data || err.message || 'Registration failed')
      }
    })
  }

  // Logout handler binding for pages that include this script
  const logoutBtn = document.getElementById('logout-btn')
  if (logoutBtn){
    logoutBtn.addEventListener('click', ()=>{
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      window.location.href = 'login.html'
    })
  }
})
