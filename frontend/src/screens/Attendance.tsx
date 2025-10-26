import React, { useEffect, useState } from 'react'
import { api } from '../lib/api'

export const Attendance: React.FC = () => {
  const [sites, setSites] = useState<any[]>([])
  const [siteId, setSiteId] = useState('')
  const [date, setDate] = useState('')
  const [shift, setShift] = useState<'day'|'night'>('day')

  useEffect(()=>{ (async()=>{ setSites(await api<any[]>('/sites')) })() }, [])

  const submit = async () => {
    await api('/attendance', { method: 'POST', body: JSON.stringify({ siteId, date, shift }) })
    alert('登録しました（ログイン中のユーザーで登録）')
  }

  return (
    <div className="field">
      <h2 style={{ marginTop: 0 }}>勤怠登録</h2>
      <p style={{ color:'#666', marginTop: 0 }}>ログイン中のユーザーとして登録されます。</p>
      <div className="field">
        <label>現場名</label>
        <select value={siteId} onChange={e=>setSiteId(e.target.value)}>
          <option value="">選択してください</option>
          {sites.map((s:any)=> (
            <option key={s.siteId?.S || s.siteId} value={s.siteId?.S || s.siteId}>{s.name?.S || s.name}</option>
          ))}
        </select>
      </div>
      <div className="row">
        <div className="field" style={{ minWidth: 220 }}>
          <label>日付</label>
          <input type="date" value={date} onChange={e=>setDate(e.target.value)} />
        </div>
        <div className="field" style={{ minWidth: 220 }}>
          <label>勤務</label>
          <select value={shift} onChange={e=>setShift(e.target.value as any)}>
            <option value="day">日勤</option>
            <option value="night">夜勤</option>
          </select>
        </div>
      </div>
      <div className="row">
        <button onClick={submit}>登録</button>
      </div>
    </div>
  )
}
