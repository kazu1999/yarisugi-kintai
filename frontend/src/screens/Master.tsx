import React, { useEffect, useState } from 'react'
import { api } from '../lib/api'

type Site = { siteId: string, name: string, dayRate: number, nightRate: number }

export const Master: React.FC = () => {
  const [sites, setSites] = useState<Site[]>([])
  const [name, setName] = useState('')
  const [dayRate, setDayRate] = useState<string>('')
  const [nightRate, setNightRate] = useState<string>('')
  const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null

  const load = async () => {
    const res = await api<Site[]>("/sites")
    setSites(res)
  }
  useEffect(() => { load() }, [])

  const onChangeDigits = (value: string, setter: (s: string)=>void) => {
    if (/^\d*$/.test(value)) setter(value)
  }

  const createSite = async () => {
    if (!token) { alert('管理者でログインしてください'); return }
    if (!name.trim()) { alert('現場名を入力してください'); return }
    const day = parseInt(dayRate || '0', 10) || 0
    const night = parseInt(nightRate || '0', 10) || 0
    try {
      await api("/sites", { method: 'POST', body: JSON.stringify({ name: name.trim(), dayRate: day, nightRate: night }) })
      setName(''); setDayRate(''); setNightRate('')
      load()
    } catch (e:any) {
      alert('権限がありません（管理者のみ）')
    }
  }

  const remove = async (id: string) => {
    if (!token) { alert('管理者でログインしてください'); return }
    try {
      await api(`/sites?id=${encodeURIComponent(id)}`, { method: 'DELETE' })
      load()
    } catch (e:any) {
      alert('権限がありません（管理者のみ）')
    }
  }

  return (
    <div className="field">
      <h2 style={{ marginTop: 0 }}>マスター管理（現場・単価）</h2>
      <div className="row" style={{ alignItems:'flex-end' }}>
        <div className="field" style={{ minWidth: 240 }}>
          <label htmlFor="site-name">現場名</label>
          <input id="site-name" placeholder="例）現場A" value={name} onChange={e=>setName(e.target.value)} />
        </div>
        <div className="field" style={{ minWidth: 180 }}>
          <label htmlFor="day-rate">日勤単価（円）</label>
          <input id="day-rate" type="text" inputMode="numeric" pattern="[0-9]*" placeholder="例）10000" value={dayRate} onChange={e=>onChangeDigits(e.target.value, setDayRate)} />
        </div>
        <div className="field" style={{ minWidth: 180 }}>
          <label htmlFor="night-rate">夜勤単価（円）</label>
          <input id="night-rate" type="text" inputMode="numeric" pattern="[0-9]*" placeholder="例）12000" value={nightRate} onChange={e=>onChangeDigits(e.target.value, setNightRate)} />
        </div>
        <button onClick={createSite}>追加（管理者）</button>
      </div>

      <div style={{ marginTop: 12 }}>
        {sites.length === 0 ? (
          <p style={{ color:'#666' }}>登録された現場がありません。</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>現場名</th>
                <th>日勤単価（円）</th>
                <th>夜勤単価（円）</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              {sites.map((s)=> (
                <tr key={s.siteId}>
                  <td>{s.name}</td>
                  <td>{s.dayRate?.toLocaleString?.() ?? s.dayRate}</td>
                  <td>{s.nightRate?.toLocaleString?.() ?? s.nightRate}</td>
                  <td><button className="btn-secondary" onClick={()=>remove(s.siteId)}>削除（管理者）</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
