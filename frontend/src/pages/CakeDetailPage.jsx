import React, { useEffect, useState } from 'react'

export default function CakeDetailPage({ slug, navigate, onAdd }) {
  const [cake, setCake] = useState(null)
  const [note, setNote] = useState('')

  useEffect(() => {
    fetch(`/api/cakes/${slug}/`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => setCake(d))
      .catch(() => setCake(null))
  }, [slug])

  if (!cake) {
    return (
      <div className="mx-auto max-w-[1360px] px-5 py-16 lg:px-7">
        <p className="text-cocoa/70">Loading cake details…</p>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-[1360px] px-5 py-8 lg:px-7">
      <div className="mb-5 text-sm text-cocoa/65">
        <button onClick={() => navigate('shop')} className="hover:underline">Cakes</button> / {cake.category} / {cake.name}
      </div>
      <div className="grid gap-10 border-b border-cocoa/20 pb-12 lg:grid-cols-[1.15fr_1fr]">
        <div className="aspect-[4/3] overflow-hidden rounded-2xl border border-cocoa/20 bg-cream">
          <img src={cake.image_url} alt={cake.name} className="h-full w-full object-cover" />
        </div>
        <div>
          {cake.badge && (
            <span className="rounded-full bg-butter px-3 py-1 text-xs text-cocoa l">{cake.badge}</span>
          )}
          <h1 className="d mt-2 text-[clamp(42px,5vw,68px)] text-cocoa">{cake.name}</h1>
          <p className="mt-2 text-lg text-cocoa/70">{cake.subtitle}</p>
          <div className="mt-4 l text-3xl tnum text-cocoa">€{Number(cake.price).toFixed(2)}</div>
          <p className="mt-4 max-w-[56ch] leading-relaxed text-cocoa/85">{cake.description}</p>

          <div className="my-5 border-t border-cocoa/20 text-sm">
            {[
              ['Flavor', cake.flavor],
              ['Size', cake.size_label],
              ['Dietary', cake.dietary_label],
              ['Allergens', cake.allergens],
              ['Availability', cake.in_stock ? `${cake.stock} ready today` : 'Sold out'],
            ].map(([k, v]) => (
              <div key={k} className="flex justify-between border-b border-cocoa/20 py-2.5">
                <span className="text-cocoa/70">{k}</span>
                <span className="l text-cocoa">{v}</span>
              </div>
            ))}
          </div>

          <input
            value={note}
            onChange={(e) => setNote(e.target.value)}
            maxLength={120}
            placeholder="Optional plaque message (e.g. Happy Birthday Sam)"
            className="mb-3 w-full rounded-xl border border-cocoa/20 bg-cream px-4 py-2.5 text-sm"
          />
          <div className="flex flex-wrap gap-2.5">
            <button
              disabled={!cake.in_stock}
              onClick={() => onAdd(cake.id, note)}
              className="h-11 rounded-full bg-cocoa px-6 text-sm text-cream l hover:bg-black disabled:opacity-40"
            >
              Add to box — €{Number(cake.price).toFixed(2)}
            </button>
            <button
              onClick={() => navigate('tour')}
              className="h-11 rounded-full border border-cocoa/20 bg-cream px-6 text-sm text-cocoa l hover:bg-cocoa/10"
            >
              See in shop tour
            </button>
          </div>
        </div>
      </div>

      <div className="py-10">
        <h2 className="d text-3xl text-cocoa">Reviews ({cake.reviews?.length || 0})</h2>
        <div className="mt-4 divide-y divide-cocoa/20 border-t border-cocoa/20">
          {cake.reviews?.length ? cake.reviews.map((r, i) => (
            <div key={i} className="py-4">
              <div className="flex justify-between l text-sm">
                <span>{r.author_name}</span>
                <span className="tnum">{r.rating}/5</span>
              </div>
              <p className="mt-1 text-sm text-cocoa/75">{r.comment}</p>
            </div>
          )) : (
            <p className="py-4 text-sm text-cocoa/65">No reviews yet.</p>
          )}
        </div>
      </div>
    </div>
  )
}
