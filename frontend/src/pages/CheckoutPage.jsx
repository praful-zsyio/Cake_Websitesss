import React, { useState } from 'react'

export default function CheckoutPage({ cart, onOrderPlaced, navigate }) {
  const [form, setForm] = useState({
    customer_name: '',
    customer_email: '',
    customer_phone: '',
    fulfillment: 'pickup',
    delivery_address: '',
    notes: '',
  })
  const [err, setErr] = useState('')
  const [confirmed, setConfirmed] = useState(null)

  const submit = async (e) => {
    e.preventDefault()
    setErr('')
    const r = await fetch('/api/checkout/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form),
    })
    const d = await r.json()
    if (!r.ok) { setErr(d.error || 'Checkout failed.'); return }
    setConfirmed(d)
    onOrderPlaced()
  }

  if (confirmed) {
    return (
      <div className="mx-auto max-w-[680px] px-5 py-16">
        <span className="rounded-full bg-butter px-3.5 py-1 text-xs l text-cocoa">Confirmed</span>
        <h1 className="d mt-3 text-[clamp(44px,6vw,72px)] text-cocoa">See you at the counter.</h1>
        <p className="mt-3 text-lg text-cocoa/75">
          Order <strong className="l tnum text-cocoa">{confirmed.order_number}</strong> is confirmed (€{Number(confirmed.total).toFixed(2)}).
        </p>
        <div className="mt-6 flex gap-2.5">
          <button onClick={() => navigate('orders')} className="h-11 rounded-full bg-cocoa px-6 text-sm text-cream l">Track order</button>
          <button onClick={() => navigate('shop')} className="h-11 rounded-full border border-cocoa/20 bg-cream px-6 text-sm text-cocoa l">Back to cakes</button>
        </div>
      </div>
    )
  }

  const fee = form.fulfillment === 'delivery' ? 6.5 : 0
  return (
    <div className="mx-auto max-w-[1360px] px-5 py-10 lg:px-7">
      <h1 className="d mb-7 text-[clamp(44px,6vw,80px)] text-cocoa">Checkout</h1>
      {!cart.items?.length ? (
        <p className="text-cocoa/75">Your box is empty. <button onClick={() => navigate('shop')} className="underline l">Browse cakes</button>.</p>
      ) : (
        <form onSubmit={submit} className="grid gap-8 lg:grid-cols-[1.4fr_1fr] lg:items-start">
          <div className="grid gap-4 rounded-2xl border border-cocoa/20 bg-cream p-6">
            <h2 className="d text-2xl text-cocoa">Your details</h2>
            {err && <div className="rounded-lg bg-red-100 px-3 py-2 text-xs text-red-800">{err}</div>}
            <div className="grid gap-3 sm:grid-cols-2">
              <input required placeholder="Full name" value={form.customer_name} onChange={(e) => setForm({ ...form, customer_name: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
              <input required placeholder="Phone" value={form.customer_phone} onChange={(e) => setForm({ ...form, customer_phone: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
            </div>
            <input required type="email" placeholder="Email" value={form.customer_email} onChange={(e) => setForm({ ...form, customer_email: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" />
            <select value={form.fulfillment} onChange={(e) => setForm({ ...form, fulfillment: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm">
              <option value="pickup">Bakery pickup (Free)</option>
              <option value="delivery">Local delivery (+€6.50)</option>
            </select>
            {form.fulfillment === 'delivery' && (
              <textarea required placeholder="Delivery address" value={form.delivery_address} onChange={(e) => setForm({ ...form, delivery_address: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" rows={2} />
            )}
            <textarea placeholder="Notes (pickup time, candles, allergies…)" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} className="rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm" rows={2} />
            <button type="submit" className="h-12 rounded-full bg-cocoa text-sm text-cream l hover:bg-black">Place order</button>
          </div>
          <div className="rounded-2xl border border-cocoa/20 bg-cream p-6">
            <h2 className="d mb-3 text-2xl text-cocoa">Summary</h2>
            {cart.items.map((item) => (
              <div key={item.id} className="flex justify-between border-b border-cocoa/15 py-2.5 text-sm">
                <span>{item.quantity}× {item.name}</span>
                <span className="l tnum">€{Number(item.line_total).toFixed(2)}</span>
              </div>
            ))}
            <div className="mt-3 flex justify-between text-sm"><span>Subtotal</span><span className="tnum">€{Number(cart.subtotal).toFixed(2)}</span></div>
            <div className="mt-1 flex justify-between text-sm"><span>Delivery</span><span className="tnum">€{fee.toFixed(2)}</span></div>
            <div className="mt-3 flex justify-between border-t border-cocoa/20 pt-3 l text-xl text-cocoa">
              <span>Total</span>
              <span className="tnum">€{(Number(cart.total) + fee).toFixed(2)}</span>
            </div>
          </div>
        </form>
      )}
    </div>
  )
}
