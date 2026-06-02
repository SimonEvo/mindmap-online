import type { JSX } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import FolderView from '@/pages/FolderView'
import Login from '@/pages/Login'
import MapEditor from '@/pages/MapEditor'
import { useAuth } from '@/store/auth'

function RequireAuth({ children }: { children: JSX.Element }) {
  const loggedIn = useAuth((s) => s.loggedIn)
  return loggedIn ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <RequireAuth>
              <FolderView />
            </RequireAuth>
          }
        />
        <Route
          path="/folder/:id"
          element={
            <RequireAuth>
              <FolderView />
            </RequireAuth>
          }
        />
        <Route
          path="/map/:id"
          element={
            <RequireAuth>
              <MapEditor />
            </RequireAuth>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
