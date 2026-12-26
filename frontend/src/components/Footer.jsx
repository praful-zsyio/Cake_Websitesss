import React, { useState } from 'react'
import { BAKERY_INFO } from '../data/assets.js'

export default function Footer({ navigate }) {
  const [email, setEmail] = useState('')
  const [msg, setMsg] = useState('')

  const join = async (e) => {
    e.preventDefault()
    const r = await fetch('/api/newsletter/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }),
    })
    const d = await r.json()
    setMsg(d.message || d.error || '')
    if (r.ok) setEmail('')
  }

  return (
    <footer className="mt-16 border-t border-cocoa/20 bg-cream py-12">
      <div className="mx-auto max-w-[1360px] px-5 lg:px-7">
        <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <div className="d text-[38px] text-cocoa">Crumb Room</div>
            <p className="mt-3 max-w-[32ch] text-sm text-cocoa/70">
              {BAKERY_INFO.address}. Open {BAKERY_INFO.hours}.
            </p>
          </div>
          <div className="grid gap-2 text-sm text-cocoa/70">
            <div className="l text-cocoa mb-1">Shop</div>
            <button type="button" onClick={() => navigate('shop')} className="text-left hover:text-black">All cakes</button>
            <button type="button" onClick={() => navigate('tour')} className="text-left hover:text-black">Interactive shop tour</button>
            <a href="/bowl-room/" className="hover:text-black">Bowl Room walkthrough</a>
            <button type="button" onClick={() => navigate('custom')} className="text-left hover:text-black">Custom orders</button>
          </div>
          <div className="grid gap-2 text-sm text-cocoa/70">
            <div className="l text-cocoa mb-1">Orders</div>
            <button type="button" onClick={() => navigate('checkout')} className="text-left hover:text-black">Checkout</button>
            <button type="button" onClick={() => navigate('orders')} className="text-left hover:text-black">Track an order</button>
            <button type="button" onClick={() => navigate('about')} className="text-left hover:text-black">About us</button>
            <button type="button" onClick={() => navigate('contact')} className="text-left hover:text-black">Contact bakery</button>
          </div>
          <div>
            <div className="l text-sm text-cocoa mb-2">Weekend bake list</div>
            <form onSubmit={join} className="flex gap-2">
              <input
                required
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="h-9 flex-1 rounded-full border border-cocoa/20 bg-paper px-3.5 text-sm"
              />
              <button type="submit" className="h-9 rounded-full bg-cocoa px-4 text-xs text-cream l hover:bg-black">Join</button>
            </form>
            {msg && <div className="mt-2 text-xs text-cocoa/70">{msg}</div>}
          </div>
        </div>
        <div className="mt-8 flex flex-wrap justify-between gap-3 border-t border-cocoa/20 pt-5 text-xs text-cocoa/65">
          <span>Use code <strong>FRESH10</strong> for 10% off orders over €25.</span>
          <span className="tnum">API: /api/cakes/ · /api/cart/ · /api/auth/ · /api/rag/query/</span>
        </div>
      </div>
    </footer>
  )
}
