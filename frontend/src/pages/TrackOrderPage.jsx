import React, { useState } from 'react'

export default function TrackOrderPage() {
  const [num, setNum] = useState('')
  const [order, setOrder] = useState(null)
  const [err, setErr] = useState('')

  const lookup = async (e) => {
    e.preventDefault()
    setErr(''); setOrder(null)
    if (!num.trim()) return
    const r = await fetch(`/api/orders/${encodeURIComponent(num.trim().toUpperCase())}/`)
    const d = await r.json()
    if (!r.ok) { setErr(d.error || 'Order not found.'); return }
    setOrder(d)
  }

  return (
    <div className="mx-auto max-w-[820px] px-5 py-12 lg:px-7">
      <h1 className="d text-[clamp(44px,6vw,80px)] text-cocoa">Track order</h1>
      <p className="mt-2 text-cocoa/70">Enter your order code (for example <strong>BR-3C728159</strong>) to check live status.</p>
      <form onSubmit={lookup} className="mt-6 flex flex-wrap gap-2.5">
        <input
          value={num}
          onChange={(e) => setNum(e.target.value)}
          placeholder="BR-XXXXXXXX"
          className="h-11 min-w-[240px] rounded-full border border-cocoa/20 bg-cream px-5 text-sm uppercase"
        />
        <button type="submit" className="h-11 rounded-full bg-cocoa px-6 text-sm text-cream l hover:bg-black">
          Check status
        </button>
      </form>
      {err && <div className="mt-5 rounded-xl border border-red-300 bg-cream px-4 py-3 text-sm text-red-800">{err}</div>}
      {order && (
        <div className="mt-6 rounded-2xl border border-cocoa/20 bg-cream p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="d text-3xl tnum text-cocoa">{order.order_number}</div>
            <span className="rounded-full bg-butter px-3.5 py-1 text-xs l text-cocoa">{order.status_label}</span>
          </div>
          <p className="mt-2 text-sm text-cocoa/70">{order.customer_name} · {order.fulfillment}</p>
          <div className="mt-4 divide-y divide-cocoa/15 border-t border-cocoa/15">
            {order.items.map((item, idx) => (
              <div key={idx} className="flex justify-between py-2.5 text-sm">
                <span>{item.quantity}× {item.cake_name}</span>
                <span className="l tnum">€{Number(item.line_total).toFixed(2)}</span>
              </div>
            ))}
          </div>
          <div className="mt-3 flex justify-between border-t border-cocoa/20 pt-3 l text-lg text-cocoa">
            <span>Total</span>
            <span className="tnum">€{Number(order.total).toFixed(2)}</span>
          </div>
        </div>
      )}
    </div>
  )
}
