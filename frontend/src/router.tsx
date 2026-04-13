import React from 'react'
import { createBrowserRouter, Navigate } from 'react-router-dom'
import { isAuthenticated } from './services/api'
import { AuthCallbackPage } from './pages/AuthCallbackPage/AuthCallbackPage'
import { LoginPage } from './pages/LoginPage/LoginPage'
import { StoresPage } from './pages/StoresPage/StoresPage'
import { UploadPage } from './pages/UploadPage/UploadPage'

function PrivateRoute({ element }: { element: React.ReactElement }) {
  return isAuthenticated() ? element : <Navigate to="/login" replace />
}

export const router = createBrowserRouter([
  { path: '/login', element: <LoginPage /> },
  { path: '/auth/callback', element: <AuthCallbackPage /> },
  { path: '/upload', element: <PrivateRoute element={<UploadPage />} /> },
  { path: '/stores', element: <PrivateRoute element={<StoresPage />} /> },
  { path: '/', element: <Navigate to="/stores" replace /> },
])
