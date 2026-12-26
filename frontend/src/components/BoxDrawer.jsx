import React, { useState } from 'react'

export default function BoxDrawer({ open, cart, onClose, onUpdateQty, onApplyCoupon, onCheckout }) {
  const [code, setCode] = useState('')
  const [err, setErr] = useState('')

  if (!open) return null

  const handleCoupon = async (e) => {
    e.preventDefault()
    setErr('')
    const res = await onApplyCoupon(code)
    if (!res.ok) setErr(res.error || 'Invalid coupon.')
  }

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-cocoa/35 p-4"
      onClick={onClose}
    >
      <aside
        aria-label="Shopping box"
        className="flex h-full w-full max-w-[380px] flex-col rounded-2xl border border-cocoa/20 bg-cream"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-cocoa/20 px-5 py-4">
          <h2 className="d text-[28px] text-cocoa">Your box</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close bag"
            className="h-9 w-9 rounded-full border border-cocoa/20 text-lg hover:bg-cocoa/10"
          >
            ×
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-5 py-2">
          {!cart.items?.length ? (
            <div className="py-10">
              <div className="d text-3xl text-cocoa">Still empty.</div>
              <p className="mt-2 text-sm text-cocoa/70">
                Pick a cake from the counter or walk through the interactive shop tour.
              </p>
            </div>
          ) : (
            cart.items.map((item) => (
              <div
                key={item.id}
                className="grid grid-cols-[56px_1fr_auto] items-center gap-3 border-b border-cocoa/15 py-3.5"
              >
                <img
                  src={item.image_url}
                  alt={item.name}
                  className="h-14 w-14 rounded-xl bg-paper object-cover"
                />
                <div>
                  <div className="l text-[15px] text-cocoa">{item.name}</div>
                  <div className="text-xs text-cocoa/60">{item.size_label}</div>
                  <div className="mt-1.5 flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => onUpdateQty(item.id, item.quantity - 1)}
                      className="flex h-7 w-7 items-center justify-center rounded-full border border-cocoa/20 bg-paper text-sm font-bold hover:bg-cocoa hover:text-cream"
                    >
                      −
                    </button>
                    <span className="min-w-[18px] text-center text-sm tnum">{item.quantity}</span>
                    <button
                      type="button"
                      onClick={() => onUpdateQty(item.id, item.quantity + 1)}
                      className="flex h-7 w-7 items-center justify-center rounded-full border border-cocoa/20 bg-paper text-sm font-bold hover:bg-cocoa hover:text-cream"
                    >
                      +
                    </button>
                  </div>
                </div>
                <div className="l text-[15px] tnum text-cocoa">€{Number(item.line_total).toFixed(2)}</div>
              </div>
            ))
          )}
        </div>

        {cart.items?.length > 0 && (
          <div className="grid gap-2.5 border-t border-cocoa/20 px-5 py-4">
            <form onSubmit={handleCoupon} className="grid grid-cols-[1fr_auto] gap-2">
              <input
                value={code}
                onChange={(e) => setCode(e.target.value)}
                placeholder="Coupon (FRESH10)"
                className="h-9 rounded-full border border-cocoa/20 bg-paper px-3.5 text-xs uppercase"
              />
              <button
                type="submit"
                className="h-9 rounded-full border border-cocoa/20 bg-cream px-4 text-xs text-cocoa l hover:bg-cocoa/10"
              >
                Apply
              </button>
            </form>
            {cart.coupon_message && <div className="text-xs text-lime-800">{cart.coupon_message}</div>}
            {err && <div className="text-xs text-red-700">{err}</div>}
            <div className="flex justify-between text-sm">
              <span>Subtotal</span>
              <span className="tnum">€{Number(cart.subtotal || 0).toFixed(2)}</span>
            </div>
            {cart.discount > 0 && (
              <div className="flex justify-between text-sm">
                <span>Discount</span>
                <span className="tnum">−€{Number(cart.discount).toFixed(2)}</span>
              </div>
            )}
            <div className="flex justify-between border-t border-cocoa/20 pt-2 l text-lg text-cocoa">
              <span>Total</span>
              <span className="tnum">€{Number(cart.total || 0).toFixed(2)}</span>
            </div>
            <button
              type="button"
              onClick={onCheckout}
              className="h-11 w-full rounded-full bg-cocoa text-sm text-cream l hover:bg-black"
            >
              Checkout for pickup or delivery
            </button>
          </div>
        )}
      </aside>
    </div>
  )
}
