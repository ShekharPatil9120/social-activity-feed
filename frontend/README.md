# Social Activity Feed - Frontend

This is a Vite + React frontend for the Social Activity Feed backend.

Quick start:

1. cd frontend
2. npm install
3. npm run dev

By default the frontend expects the backend at `http://127.0.0.1:8000`. To change, set `REACT_APP_API_BASE` in your environment.

Features:
- Login / Signup (JWT stored in localStorage)
- Activity feed
- Create post
- Profile view with follow/block
- Like posts
- TailwindCSS styling

Files of interest:
- `src/context/AuthContext.jsx` - authentication state and helpers
- `src/api/axios.js` - Axios instance with Authorization header interceptor
- `src/pages` - route pages
- `src/components` - shared components
