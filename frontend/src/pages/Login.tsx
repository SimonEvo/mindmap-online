import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { Button, Input } from '@/components/ui'
import { useAuth } from '@/store/auth'

export default function Login() {
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const login = useAuth((s) => s.login)
  const navigate = useNavigate()

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      await login(password)
      navigate('/')
    } catch {
      setError('密码错误')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="flex h-full items-center justify-center bg-slate-50">
      <form
        onSubmit={submit}
        className="w-80 rounded-lg bg-white p-6 shadow-sm"
      >
        <h1 className="mb-4 text-xl font-semibold text-slate-900">思维导图</h1>
        <Input
          type="password"
          placeholder="密码"
          autoFocus
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="mb-3 w-full"
        />
        {error && <p className="mb-2 text-sm text-red-600">{error}</p>}
        <Button type="submit" disabled={busy} className="w-full">
          {busy ? '登录中…' : '登录'}
        </Button>
      </form>
    </div>
  )
}
