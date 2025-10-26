import React, { useState } from 'react'
import { api } from '../lib/api'

export const Preview: React.FC = () => {
  const SHEET_ID = '1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ'
  const GID_INVOICE = '1378244737'   // 「請求書」
  const GID_SETTLEMENT = '1358231064' // 「精算書」

  const [url, setUrl] = useState<string | null>(null)
  const [label, setLabel] = useState<string>('')
  const [loading, setLoading] = useState(false)
  const [hint, setHint] = useState<string | null>(null)
  const [year, setYear] = useState<number>(new Date().getFullYear())
  const [month, setMonth] = useState<number>(new Date().getMonth()+1)

  const generate = async (gid: string, lbl: string, type: 'invoice'|'settlement') => {
    setLoading(true)
    setHint(null)
    try {
      // fill sheet values
      const body = { year, month, type }
      await api('/report/fill', { method: 'POST', body: JSON.stringify(body) })

      const u = new URL(`https://docs.google.com/spreadsheets/d/${SHEET_ID}/export`)
      u.searchParams.set('format', 'pdf')
      u.searchParams.set('gid', gid)
      u.searchParams.set('portrait', 'true')
      u.searchParams.set('scale', '4')
      u.searchParams.set('gridlines', 'false')
      u.searchParams.set('printtitle', 'false')
      setUrl(u.toString())
      setLabel(lbl)
      setHint('開けない場合は「ダウンロード」をお試しください。')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="field">
      <h2 style={{ marginTop: 0 }}>PDFダウンロード</h2>
      <p style={{ color: '#666', marginTop: 0 }}>対象タブ: 「請求書」/「精算書」</p>
      <div className="row">
        <div className="field" style={{ minWidth: 140 }}>
          <label>年</label>
          <input type="number" value={year} onChange={e=>setYear(parseInt(e.target.value||'0',10))} />
        </div>
        <div className="field" style={{ minWidth: 120 }}>
          <label>月</label>
          <input type="number" value={month} onChange={e=>setMonth(parseInt(e.target.value||'0',10))} min={1} max={12} />
        </div>
      </div>
      <div className="row" style={{ marginTop: 8 }}>
        <button onClick={()=>generate(GID_INVOICE, '請求書', 'invoice')} disabled={loading}>{loading ? '生成中...' : '請求書のダウンロード'}</button>
        <button onClick={()=>generate(GID_SETTLEMENT, '精算書', 'settlement')} disabled={loading} className="btn-secondary">{loading ? '生成中...' : '精算書のダウンロード'}</button>
      </div>
      {url && (
        <div style={{ marginTop: 12 }}>
          <span style={{ marginRight: 8 }}>{label}:</span>
          <a href={url} target="_blank" rel="noreferrer">ダウンロード</a>
        </div>
      )}
      {hint && <p style={{ color: '#666' }}>{hint}</p>}
    </div>
  )
}
