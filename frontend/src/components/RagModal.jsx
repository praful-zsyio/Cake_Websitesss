import React, { useState } from 'react'

export default function RagModal({ open, onClose }) {
  const [input, setInput] = useState('What eggless or vegan cakes do you have?')
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)

  if (!open) return null

  const ask = async (e) => {
    e.preventDefault()
    if (!input.trim()) return
    setBusy(true)
    try {
      const r = await fetch('/api/rag/query/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: input }),
      })
      if (r.ok) setResult(await r.json())
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-cocoa/35 p-4" onClick={onClose}>
      <div
        className="w-full max-w-lg rounded-2xl border border-cocoa/20 bg-cream p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between">
          <h2 className="d text-3xl text-cocoa">Bakehouse RAG</h2>
          <button
            type="button"
            onClick={onClose}
            className="h-8 w-8 rounded-full border border-cocoa/20 hover:bg-cocoa/10"
          >
            ×
          </button>
        </div>
        <p className="mt-1 text-xs text-cocoa/65">
          Grounded TF-IDF retrieval over live cake catalog, allergens, coupons, and bakery policies.
        </p>
        <form onSubmit={ask} className="mt-4 flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about flavors, allergens, delivery, coupons…"
            className="flex-1 rounded-full border border-cocoa/20 bg-paper px-4 py-2 text-sm"
          />
          <button type="submit" className="rounded-full bg-cocoa px-5 text-sm text-cream l hover:bg-black">
            {busy ? '…' : 'Ask'}
          </button>
        </form>
        {result && (
          <div className="mt-4 rounded-xl border border-cocoa/15 bg-paper p-4 text-sm leading-relaxed">
            <p className="text-cocoa">{result.answer}</p>
            {result.sources?.length > 0 && (
              <div className="mt-3 flex flex-wrap gap-1.5">
                {result.sources.map((s) => (
                  <span
                    key={s.id}
                    className="rounded-full border border-cocoa/15 bg-cream px-2.5 py-0.5 text-xs l text-cocoa"
                  >
                    {s.title} · {s.score}
                  </span>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
