import axios from './axios'

export const login = (data) => axios.post('/auth/login/', data)
export const register = (data) => axios.post('/auth/register/', data)
export const refreshToken = (data) => axios.post('/auth/token/refresh/', data)

export const fetchActivities = () => axios.get('/activity/')
export const fetchPosts = () => axios.get('/posts/')
export const createPost = (data) => axios.post('/posts/', data)
export const likePost = (id) => axios.post(`/posts/${id}/like/`)

export const followUser = (id) => axios.post(`/users/${id}/follow/`)
export const blockUser = (id) => axios.post(`/users/${id}/block/`)
