import React, { useState } from 'react'

export default function CustomOrdersPage() {
  const [form, setForm] = useState({
    name: '',
    email: '',
    phone: '',
    event_date: '',
    flavor: '',
    servings: 20,
    budget: '',
    inspiration_notes: '',
  })
  const [status, setStatus] = useState({ type: '', text: '' })
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setStatus({ type: '', text: '' })
    setBusy(true)
    try {
      const r = await fetch('/api/custom-orders/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })
      const d = await r.json()
      if (!r.ok) {
        setStatus({ type: 'error', text: d.error || 'Could not submit request.' })
        return
      }
      setStatus({ type: 'success', text: d.message || 'Custom cake request sent!' })
      setForm({
        name: '',
        email: '',
        phone: '',
        event_date: '',
        flavor: '',
        servings: 20,
        budget: '',
        inspiration_notes: '',
      })
    } catch {
      setStatus({ type: 'error', text: 'Could not reach backend server.' })
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mx-auto grid max-w-[1360px] gap-10 px-5 py-12 lg:grid-cols-[1fr_1.1fr] lg:px-7">
      <div>
        <h1 className="d text-[clamp(46px,6vw,84px)] text-cocoa">Custom cakes</h1>
        <p className="mt-4 max-w-[46ch] text-lg text-cocoa/70">
          Weddings, birthdays, studio launches, or a three-tier burnt Basque centerpiece. Share your date, headcount, and flavor notes.
        </p>
        <div className="mt-6 border-t border-cocoa/20 text-sm">
          {[
            ['Lead time', '48 hours minimum'],
            ['Dietary options', 'Classic, eggless, vegan, GF'],
            ['Tasting boxes', 'Available Fridays'],
          ].map(([k, v]) => (
            <div key={k} className="flex justify-between border-b border-cocoa/20 py-3.5">
              <span className="l text-cocoa">{k}</span>
              <span className="text-cocoa/75">{v}</span>
            </div>
          ))}
        </div>
      </div>

      <form onSubmit={submit} className="grid gap-3.5 rounded-2xl border border-cocoa/20 bg-cream p-6">
        <div className="d text-2xl text-cocoa">Request form</div>
        {status.text && (
          <div className={`rounded-xl px-4 py-2.5 text-sm ${status.type === 'error' ? 'bg-red-100 text-red-800' : 'bg-butter text-cocoa l'}`}>
            {status.text}
          </div>
        )}
        <div className="grid gap-3 sm:grid-cols-2">
          <input required placeholder="Full name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
          <input required type="email" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
        </div>
        <div className="grid gap-3 sm:grid-cols-2">
          <input placeholder="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
          <input type="date" value={form.event_date} onChange={(e) => setForm({ ...form, event_date: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
        </div>
        <div className="grid gap-3 sm:grid-cols-3">
          <input placeholder="Flavor (e.g. Cocoa)" value={form.flavor} onChange={(e) => setForm({ ...form, flavor: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
          <input type="number" min={4} placeholder="Servings" value={form.servings} onChange={(e) => setForm({ ...form, servings: Number(e.target.value) })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
          <input placeholder="Budget (e.g. ₹2500)" value={form.budget} onChange={(e) => setForm({ ...form, budget: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
        </div>
        <textarea required rows={4} placeholder="Cake notes, colors, plaque text, or allergies…" value={form.inspiration_notes} onChange={(e) => setForm({ ...form, inspiration_notes: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
        <button disabled={busy} type="submit" className="h-11 rounded-full bg-cocoa px-6 text-sm text-cream l hover:bg-black disabled:opacity-50">
          {busy ? 'Sending…' : 'Send custom request'}
        </button>
      </form>
    </div>
  )
}
