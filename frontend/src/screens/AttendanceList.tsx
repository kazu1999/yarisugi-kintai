import React, { useEffect, useState } from 'react'
import { api } from '../lib/api'

 type Item = { userId: string, date: string, siteId: string, shift: 'day'|'night' }
 type Site = { siteId: string, name: string }

 export const AttendanceList: React.FC = () => {
  const [items, setItems] = useState<Item[]>([])
  const [month, setMonth] = useState<string>(new Date().toISOString().slice(0,7))
  const [loading, setLoading] = useState(false)
  const [sitesMap, setSitesMap] = useState<Record<string,string>>({})

  const loadSites = async () => {
    const sites = await api<Site[]>(`/sites`)
    const map: Record<string,string> = {}
    for (const s of sites) map[(s as any).siteId?.S || (s as any).siteId || s.siteId] = (s as any).name?.S || (s as any).name || s.name
    setSitesMap(map)
  }

  const load = async () => {
    setLoading(true)
    try {
      const res = await api<Item[]>(`/attendance?month=${month}`)
      setItems(res)
    } finally {
      setLoading(false)
    }
  }

  useEffect(()=>{ loadSites() }, [])
  useEffect(()=>{ load() }, [month])

  const updateShift = async (it: Item, next: 'day'|'night') => {
    await api('/attendance', { method: 'POST', body: JSON.stringify({ siteId: it.siteId, date: it.date, shift: next }) })
    load()
  }

  const remove = async (date: string) => {
    await api(`/attendance?date=${encodeURIComponent(date)}`, { method: 'DELETE' })
    load()
  }

  return (
    <div className="field">
      <h2 style={{ marginTop: 0 }}>勤怠一覧（月次）</h2>
      <div className="row" style={{ marginBottom: 4 }}>
        <div className="field">
          <label>対象月</label>
          <input type="month" value={month} onChange={e=>setMonth(e.target.value)} />
        </div>
        <div className="row" style={{ alignItems:'flex-end' }}>
          <button onClick={load} disabled={loading}>再読み込み</button>
        </div>
      </div>
      {items.length === 0 ? (
        <p style={{ color:'#666' }}>データがありません。</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>日付</th>
              <th>現場名</th>
              <th>勤務</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            {items.map(it => (
              <tr key={it.date}>
                <td>{it.date}</td>
                <td>{sitesMap[it.siteId] || it.siteId}</td>
                <td>{it.shift === 'day' ? '日勤' : '夜勤'}</td>
                <td>
                  <button onClick={()=>updateShift(it, it.shift === 'day' ? 'night' : 'day')}>勤務を切替</button>
                  <button onClick={()=>remove(it.date)} className="btn-secondary" style={{ marginLeft: 8 }}>削除</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
 }
