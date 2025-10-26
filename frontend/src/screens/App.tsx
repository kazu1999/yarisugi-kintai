import React from 'react'
import { Link, Outlet, useNavigate } from 'react-router-dom'
import { getLoggedInDisplayName, getToken } from '../lib/auth'

export const App: React.FC = () => {
  const nav = useNavigate()
  const token = getToken()
  const display = getLoggedInDisplayName()
  const logout = () => { localStorage.removeItem('token'); nav('/') }
  return (
    <div className="container">
      <div className="card" style={{ marginBottom: 12 }}>
        <div className="row">
          <h1 style={{ margin: 0, fontSize: 20 }}>勤怠システム</h1>
          <div className="spacer" />
          <span style={{ color: '#666' }}>{token ? (display || 'ログイン中') : '未ログイン'}</span>
          {token && <button className="btn-secondary" onClick={logout}>ログアウト</button>}
        </div>
        <nav className="nav" style={{ marginTop: 8 }}>
          {!token ? (
            <>
              <Link to="/">ログイン</Link>
              <Link to="/register">新規登録</Link>
            </>
          ) : (
            <>
              <Link to="/master">マスター管理</Link>
              <Link to="/attendance">勤怠登録</Link>
              <Link to="/attendance/list">勤怠一覧</Link>
              <Link to="/preview">PDFダウンロード</Link>
            </>
          )}
        </nav>
      </div>
      <div className="card">
        <Outlet />
      </div>
    </div>
  )
}
