import React from 'react'

export default function CakeCard({ cake, onOpenDetail, onAdd }) {
  return (
    <article className="flex flex-col overflow-hidden rounded-2xl border border-cocoa/20 bg-cream">
      <button
        type="button"
        onClick={() => onOpenDetail(cake.slug)}
        className="relative aspect-[4/3] w-full overflow-hidden bg-paper text-left"
      >
        <img
          src={cake.image_url}
          alt={cake.name}
          loading="lazy"
          className="h-full w-full object-cover transition-transform duration-300 hover:scale-105"
        />
        {cake.badge && (
          <span className="absolute left-3 top-3 rounded-full bg-butter px-3 py-1 text-xs text-cocoa l">
            {cake.badge}
          </span>
        )}
      </button>
      <div className="flex flex-1 flex-col p-4">
        <h3 className="d text-[25px] text-cocoa" style={{ fontStretch: '69%' }}>
          <button type="button" onClick={() => onOpenDetail(cake.slug)} className="text-left hover:underline">
            {cake.name}
          </button>
        </h3>
        <div className="mt-1 text-xs text-cocoa/60">
          {cake.category} · {cake.dietary_label} · {cake.size_label}
        </div>
        <p className="mt-2 flex-1 text-sm text-cocoa/75">{cake.subtitle}</p>
        <div className="mt-4 flex items-center justify-between border-t border-cocoa/15 pt-3">
          <div>
            <span className="l text-[21px] tnum text-cocoa">€{Number(cake.price).toFixed(2)}</span>
            {cake.compare_at_price && (
              <span className="ml-1.5 text-xs text-cocoa/50 line-through tnum">
                €{Number(cake.compare_at_price).toFixed(2)}
              </span>
            )}
          </div>
          <button
            type="button"
            disabled={!cake.in_stock}
            onClick={() => onAdd(cake.id)}
            className="h-9 rounded-full bg-cocoa px-4 text-xs text-cream l hover:bg-black disabled:opacity-40"
          >
            {cake.in_stock ? 'Add to box' : 'Sold out'}
          </button>
        </div>
      </div>
    </article>
  )
}
