import { create } from '@wppconnect-team/wppconnect'
import fetch from 'node-fetch'
import dotenv from 'dotenv'
dotenv.config({ path: '../.env' })
import fs from 'fs'
import path from 'path'

async function startBot() {
  const client = await create({
    session: 'bot-session',
    headless: false,
    useChrome: true,
    autoClose: false,
    browserArgs: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--start-maximized'
    ]
  })

  client.onMessage(async (message) => {
    const txt = message?.body || ''
    const chatId = message?.chatId || message?.from
    const trigger = /atualiza\s*a[ií]/i.test(txt)
    if (!trigger) return
    try {
      let res = await fetch('http://127.0.0.1:5000/digest')
      if (!res.ok) {
        res = await fetch('http://127.0.0.1:5000/messages')
      }
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const js = await res.json()
      const apis = js?.apis || []
      const messageBlocks = js?.messages || []

      const storeDir = path.join(process.cwd(), 'data')
      const storeFile = path.join(storeDir, 'seen.json')
      if (!fs.existsSync(storeDir)) fs.mkdirSync(storeDir, { recursive: true })
      let seen = {}
      if (fs.existsSync(storeFile)) {
        try { seen = JSON.parse(fs.readFileSync(storeFile, 'utf8')) } catch { seen = {} }
      }
      const today = new Date().toISOString().slice(0,10)
      if (!seen[today]) seen[today] = {}

      if (apis.length === 0 && messageBlocks.length) {
        for (const m of messageBlocks) {
          await client.sendText(chatId, m)
        }
        return
      }
      for (const api of apis) {
        const lines = []
        lines.push(`📰 *Noticias ${api.name}*`)
        lines.push('━━━━━━━━━━━━━━━━━━━━━━')
        let idx = 0
        for (const sec of (api.sections || [])) {
          for (const it of (sec.items || [])) {
            const url = it.url || ''
            const key = (url || (it.title || '')).toLowerCase()
            if (seen[today][key]) continue
            seen[today][key] = true
            idx += 1
            const fonte = it.source || 'Fonte'
            const pub = it.published ? new Date(it.published) : null
            const data = pub ? pub.toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) : ''
            const titulo = (it.title || '').split(' | ')[0]
            lines.push(`${idx}️⃣ *${titulo}*`)
            lines.push(`🗞️ via ${fonte}${data ? ` • ${data}` : ''}`)
          }
        }
        lines.push('━━━━━━━━━━━━━━━━━━━━━━')
        lines.push('💡 _Mantenha-se informado!_')
        await client.sendText(chatId, lines.join('\n'))
        const links = []
        for (const sec of (api.sections || [])) {
          for (const it of (sec.items || [])) {
            if (it.url) links.push(`🔗 Saiba mais: ${it.url}`)
          }
        }
        if (links.length) {
          await client.sendText(chatId, links.slice(0,5).join('\n'))
        }
      }
      fs.writeFileSync(storeFile, JSON.stringify(seen, null, 2), 'utf8')
    } catch (e) {
      console.error('update error:', e?.message || e)
      await client.sendText(chatId, `❗ Erro ao atualizar notícias: ${e?.message || 'falha na requisição'}`)
    }
  })
}

startBot()
