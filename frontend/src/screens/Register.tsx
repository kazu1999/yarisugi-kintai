import React, { useState } from 'react'
import { api } from '../lib/api'
import { useNavigate } from 'react-router-dom'

export const Register: React.FC = () => {
  const nav = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    try {
      await api("/auth/register", { method: 'POST', body: JSON.stringify({ name, email, password }) })
      nav('/')
    } catch (e: any) {
      setError(e.message || '登録に失敗しました')
    }
  }

  return (
    <form onSubmit={onSubmit} className="field">
      <h2 style={{ marginTop: 0 }}>新規登録</h2>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      <div className="field">
        <label>名前</label>
        <input value={name} onChange={e => setName(e.target.value)} required />
      </div>
      <div className="field">
        <label>メールアドレス</label>
        <input value={email} onChange={e => setEmail(e.target.value)} required />
      </div>
      <div className="field">
        <label>パスワード</label>
        <input type="password" value={password} onChange={e => setPassword(e.target.value)} required />
      </div>
      <div className="row">
        <button type="submit">登録</button>
      </div>
    </form>
  )
}
