// guards.js — authentication guard helpers
export function getToken(){
  return localStorage.getItem('access_token')
}

export function redirectToLoginIfNoToken(){
  if (!getToken()){
    window.location.href = 'login.html'
  }
}

export function redirectToFeedIfLoggedIn(){
  if (getToken()){
    window.location.href = 'feed.html'
  }
}
