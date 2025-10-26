import type { APIGatewayProxyHandlerV2 } from 'aws-lambda';
import { DynamoDBClient, QueryCommand, ScanCommand } from '@aws-sdk/client-dynamodb'
import { unmarshall } from '@aws-sdk/util-dynamodb'
import jwt from 'jsonwebtoken'
import { google } from 'googleapis'

import * as process from 'process';

const ddb = new DynamoDBClient({})
const ATTENDANCE_TABLE = process.env.ATTENDANCE_TABLE as string
const SITES_TABLE = process.env.SITES_TABLE as string
const JWT_SECRET = process.env.JWT_SECRET as string
const DEFAULT_SHEET_ID = '1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ'


function getIdentifierFromAuth(event: any): { email: string, name?: string, role?: string } | null {
  const auth = event.headers?.authorization || event.headers?.Authorization
  if (!auth || !auth.startsWith('Bearer ')) return null
  try {
    const payload = jwt.verify(auth.slice(7), JWT_SECRET) as any
    return { email: payload.email, name: payload.name, role: payload.role }
  } catch {
    return null
  }
}

async function buildExportUrl(sheetId: string, gid: string, params?: Record<string,string>): Promise<string> {
  const url = new URL(`https://docs.google.com/spreadsheets/d/${sheetId}/export`)
  url.searchParams.set('format', 'pdf')
  url.searchParams.set('gid', gid)
  url.searchParams.set('portrait', (params?.portrait ?? 'true'))
  url.searchParams.set('scale', (params?.scale ?? '4'))
  url.searchParams.set('gridlines', (params?.gridlines ?? 'false'))
  url.searchParams.set('printtitle', (params?.printtitle ?? 'false'))
  return url.toString()
}

export const handler: APIGatewayProxyHandlerV2 = async (event) => {
  try {
    const method = event.requestContext.http.method
    const pathname = event.rawPath || ''

    if (method === 'POST' && pathname.endsWith('/report/fill')) {
      const auth = getIdentifierFromAuth(event)
      if (!auth) return { statusCode: 401, body: JSON.stringify({ message: 'unauthorized' }) }
      const body = JSON.parse(event.body || '{}')
      const { year, month, type } = body // type: 'settlement' | 'invoice'
      if (!year || !month || !type) return { statusCode: 400, body: JSON.stringify({ message: 'year, month, type required' }) }
      const ym = `${year}-${String(month).padStart(2,'0')}`

      // load sites with rates
      const sitesScan = await ddb.send(new ScanCommand({ TableName: SITES_TABLE }))
      const sites = (sitesScan.Items || []).map(x=>unmarshall(x)) as any[]
      const siteMap: Record<string, { name: string, dayRate: number, nightRate: number }> = {}
      for (const s of sites) siteMap[s.siteId] = { name: s.name, dayRate: Number(s.dayRate||0), nightRate: Number(s.nightRate||0) }

      // query attendance: user scope for settlement, all users for invoice
      let perUserEmails: string[]
      if (type === 'settlement') {
        perUserEmails = [auth.email]
      } else {
        // invoice: all users -> need to scan users? We aggregate across attendance table by scanning month per user is expensive.
        // Simplification: scan all attendance records for the month (PAY_PER_REQUEST). In prod, use GSI. Here acceptable.
        perUserEmails = []
      }

      const aggregatesBySite: Record<string, { dayCount: number, nightCount: number }> = {}

      if (type === 'settlement') {
        const res = await ddb.send(new QueryCommand({
          TableName: ATTENDANCE_TABLE,
          KeyConditionExpression: '#u = :u AND begins_with(#d, :m) ',
          ExpressionAttributeNames: { '#u': 'userId', '#d': 'date' },
          ExpressionAttributeValues: { ':u': { S: auth.email }, ':m': { S: ym } }
        }))
        const items = (res.Items || []).map(it=>unmarshall(it)) as any[]
        for (const it of items) {
          const agg = aggregatesBySite[it.siteId] || { dayCount: 0, nightCount: 0 }
          if (it.shift === 'day') agg.dayCount += 1; else agg.nightCount += 1
          aggregatesBySite[it.siteId] = agg
        }
      } else {
        // invoice: naive month scan across all partition keys - not efficient but OK for demo
        // Fetch all users' keys by scanning sites? Not available; do full table scan and filter by prefix
        const scanRes = await ddb.send(new ScanCommand({ TableName: ATTENDANCE_TABLE }))
        const all = (scanRes.Items || []).map(it=>unmarshall(it)) as any[]
        for (const it of all) {
          if (typeof it.date === 'string' && it.date.startsWith(ym)) {
            const agg = aggregatesBySite[it.siteId] || { dayCount: 0, nightCount: 0 }
            if (it.shift === 'day') agg.dayCount += 1; else agg.nightCount += 1
            aggregatesBySite[it.siteId] = agg
          }
        }
      }

      // compute per site totals
      const rows: Array<{ siteName: string, total: number }> = []
      let grand = 0
      for (const [siteId, cnt] of Object.entries(aggregatesBySite)) {
        const rate = siteMap[siteId] || { name: siteId, dayRate: 0, nightRate: 0 }
        const total = cnt.dayCount * rate.dayRate + cnt.nightCount * rate.nightRate
        rows.push({ siteName: rate.name, total })
        grand += total
      }
      rows.sort((a,b)=>a.siteName.localeCompare(b.siteName))

      // Attempt writing to Google Sheets if creds provided
      const clientEmail = process.env.GOOGLE_CLIENT_EMAIL
      const privateKeyRaw = process.env.GOOGLE_PRIVATE_KEY
      const sheetId = process.env.SPREADSHEET_ID || DEFAULT_SHEET_ID
      const canWrite = !!(clientEmail && privateKeyRaw)
      if (canWrite) {
        const privateKey = privateKeyRaw!.replace(/\\n/g, '\n')
        const jwtClient = new google.auth.JWT(clientEmail, undefined as any, privateKey, [
          'https://www.googleapis.com/auth/spreadsheets'
        ])
        const sheets = google.sheets({ version: 'v4', auth: jwtClient })

        const sheetName = type === 'settlement' ? '精算書雛形' : '請求書雛形'

        // Clear old rows (G and AD columns from row 13)
        await sheets.spreadsheets.values.clear({
          spreadsheetId: sheetId,
          range: `${sheetName}!G13:G`
        })
        await sheets.spreadsheets.values.clear({
          spreadsheetId: sheetId,
          range: `${sheetName}!AD13:AD`
        })

        // Write header cells
        const updates: Array<{ range: string, values: any[][] }> = []
        if (type === 'settlement') {
          updates.push({ range: `${sheetName}!B3`, values: [[auth.name || '']] })
        }
        updates.push({ range: `${sheetName}!I8`, values: [[grand]] })
        // Year/Month
        updates.push({ range: `${sheetName}!B5`, values: [[Number(year)]] })
        updates.push({ range: `${sheetName}!F5`, values: [[Number(month)]] })

        if (updates.length) {
          await sheets.spreadsheets.values.batchUpdate({
            spreadsheetId: sheetId,
            requestBody: {
              valueInputOption: 'RAW',
              data: updates
            }
          })
        }

        if (rows.length) {
          await sheets.spreadsheets.values.update({
            spreadsheetId: sheetId,
            range: `${sheetName}!G13:G${13 + rows.length - 1}`,
            valueInputOption: 'RAW',
            requestBody: { values: rows.map(r => [r.siteName]) }
          })
          await sheets.spreadsheets.values.update({
            spreadsheetId: sheetId,
            range: `${sheetName}!AD13:AD${13 + rows.length - 1}`,
            valueInputOption: 'RAW',
            requestBody: { values: rows.map(r => [r.total]) }
          })
        }
      }

      return { statusCode: 200, body: JSON.stringify({ year, month, type, grandTotal: grand, rows, wrote: canWrite }) }
    }

    // GET /report/preview (PDF proxy)
    const qp = event.queryStringParameters || {}
    const sheetId = qp.sheetId || DEFAULT_SHEET_ID
    const gid = qp.gid
    if (!gid) {
      return { statusCode: 400, body: JSON.stringify({ message: 'gid is required' }) }
    }
    const url = await buildExportUrl(sheetId, gid, qp as any)
    const res = await fetch(url)
    if (!res.ok) return { statusCode: 502, body: JSON.stringify({ message: `fetch failed: ${res.status}` }) }
    const arrayBuf = await res.arrayBuffer()
    const body = Buffer.from(arrayBuf).toString('base64')
    return {
      statusCode: 200,
      headers: { 'Content-Type': 'application/pdf', 'Cache-Control': 'no-store' },
      // @ts-ignore
      isBase64Encoded: true,
      body
    }
  } catch (e: any) {
    return { statusCode: 500, body: JSON.stringify({ message: e.message }) }
  }
};
