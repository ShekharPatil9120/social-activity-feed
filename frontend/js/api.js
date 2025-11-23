// api.js - fetch wrapper with JWT token injection
const API_BASE = window.__API_BASE__ || 'http://127.0.0.1:8000'

function getHeaders(isJSON = true){
  const headers = {}
  if (isJSON) headers['Content-Type'] = 'application/json'
  const token = localStorage.getItem('access_token')
  if (token) headers['Authorization'] = `Bearer ${token}`
  return headers
}

async function handleResponse(resp){
  // If unauthorized, clear tokens and redirect to login
  if (resp.status === 401){
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    window.location.href = 'login.html'
    const err401 = new Error('Unauthorized')
    err401.status = 401
    throw err401
  }

  if (!resp.ok){
    const text = await resp.text()
    let data = text
    try{ data = JSON.parse(text) }catch(e){}
    const err = new Error(resp.statusText || 'Request failed')
    err.status = resp.status
    err.data = data
    throw err
  }
  const contentType = resp.headers.get('content-type') || ''
  if (contentType.includes('application/json')) return resp.json()
  return resp.text()
}

export async function apiRequest(path, method='GET', body=null){
  let opts = { method }
  // if body is FormData, do not set Content-Type (browser will set it)
  if (body instanceof FormData){
    opts.body = body
    opts.headers = getHeaders(false)
  } else {
    opts.headers = getHeaders(!!body)
    if (body) opts.body = typeof body === 'string' ? body : JSON.stringify(body)
  }
  const resp = await fetch(`${API_BASE}${path}`, opts)
  return handleResponse(resp)
}

export async function apiGet(path){ return apiRequest(path, 'GET', null) }
export async function apiPost(path, body=null){ return apiRequest(path, 'POST', body) }
export async function apiDelete(path){ return apiRequest(path, 'DELETE', null) }

export async function apiUpload(path, formData){
  // helper for multipart uploads
  const opts = { method: 'POST', body: formData, headers: getHeaders(false) }
  const resp = await fetch(`${API_BASE}${path}`, opts)
  return handleResponse(resp)
}

export function setApiBase(url){ window.__API_BASE__ = url }
