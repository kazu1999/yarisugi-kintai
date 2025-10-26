import React, { useState } from 'react'
import { api } from '../lib/api'
import { useNavigate } from 'react-router-dom'

export const Login: React.FC = () => {
  const nav = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    try {
      const res = await api<{ token: string }>("/auth/login", { method: 'POST', body: JSON.stringify({ email, password }) })
      localStorage.setItem('token', res.token)
      nav('/master')
    } catch (e: any) {
      setError(e.message || 'ログインに失敗しました')
    }
  }

  return (
    <form onSubmit={onSubmit} className="field">
      <h2 style={{ marginTop: 0 }}>ログイン</h2>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      <div className="field">
        <label>メールアドレス</label>
        <input value={email} onChange={e => setEmail(e.target.value)} required />
      </div>
      <div className="field">
        <label>パスワード</label>
        <input type="password" value={password} onChange={e => setPassword(e.target.value)} required />
      </div>
      <div className="row">
        <button type="submit">ログイン</button>
      </div>
    </form>
  )
}
