import React, { useState } from 'react'
import { BAKERY_INFO } from '../data/assets.js'

export default function ContactPage() {
  const [form, setForm] = useState({ name: '', email: '', phone: '', desc: '' })
  const [status, setStatus] = useState({ type: '', text: '' })
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setStatus({ type: '', text: '' })
    setBusy(true)
    try {
      const r = await fetch('/api/contact/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })
      const d = await r.json()
      if (!r.ok) {
        setStatus({ type: 'error', text: d.error || 'Could not send message.' })
        return
      }
      setStatus({ type: 'success', text: d.message || 'Message sent!' })
      setForm({ name: '', email: '', phone: '', desc: '' })
    } catch {
      setStatus({ type: 'error', text: 'Could not reach backend server.' })
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mx-auto grid max-w-[1360px] gap-10 px-5 py-12 lg:grid-cols-[1fr_1.1fr] lg:px-7">
      <div>
        <h1 className="d text-[clamp(46px,6vw,84px)] text-cocoa">Contact</h1>
        <p className="mt-4 max-w-[44ch] text-cocoa/70">Questions about allergens, same-day whole cakes, or corporate drops? Write to the counter.</p>
        <div className="mt-6 border-t border-cocoa/20 text-sm">
          {[
            ['Hours', BAKERY_INFO.hours],
            ['Pickup', BAKERY_INFO.address],
            ['Email', BAKERY_INFO.email],
          ].map(([k, v]) => (
            <div key={k} className="flex justify-between gap-4 border-b border-cocoa/20 py-3.5">
              <span className="l text-cocoa">{k}</span>
              <span className="text-right text-cocoa/75">{v}</span>
            </div>
          ))}
        </div>
      </div>

      <form onSubmit={submit} className="grid gap-3.5 rounded-2xl border border-cocoa/20 bg-cream p-6">
        <div className="d text-2xl text-cocoa">Message the bakery</div>
        {status.text && (
          <div className={`rounded-xl px-4 py-2.5 text-sm ${status.type === 'error' ? 'bg-red-100 text-red-800' : 'bg-butter text-cocoa l'}`}>
            {status.text}
          </div>
        )}
        <input required placeholder="Full name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
        <div className="grid gap-3 sm:grid-cols-2">
          <input required type="email" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
          <input placeholder="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
        </div>
        <textarea required rows={4} placeholder="Your message…" value={form.desc} onChange={(e) => setForm({ ...form, desc: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
        <button disabled={busy} type="submit" className="h-11 rounded-full bg-cocoa px-6 text-sm text-cream l hover:bg-black disabled:opacity-50">
          {busy ? 'Sending…' : 'Send message'}
        </button>
      </form>
    </div>
  )
}
