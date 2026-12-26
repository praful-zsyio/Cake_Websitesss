import React, { useState } from 'react'
import { SITE_IMAGES } from '../data/assets.js'

const ROOMS = [
  { id: 'counter', name: 'Counter', desc: 'Fresh bakes lined up at nine. Tap a dot to add to your box.', img: SITE_IMAGES.tourCounter },
  { id: 'display', name: 'Display', desc: 'Fruit, cream, and eggless layer cakes kept cool behind glass.', img: SITE_IMAGES.tourDisplay },
  { id: 'bench', name: 'Bench', desc: 'Every plaque is piped by hand while you wait.', img: SITE_IMAGES.tourBench },
  { id: 'oven', name: 'Ovens', desc: 'Deep dark cocoa and blistered Basque rounds straight off the stone.', img: SITE_IMAGES.tourOven },
]

export default function TourPage({ cakes, onAdd }) {
  const [idx, setIdx] = useState(0)
  const [lights, setLights] = useState(true)
  const [fresh, setFresh] = useState(true)
  const [openId, setOpenId] = useState(null)
  const room = ROOMS[idx]
  const roomCakes = cakes.filter((c) => c.tour_room === room.id)

  return (
    <div className="mx-auto max-w-[1360px] px-5 py-8 lg:px-7">
      <div className="mb-5 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="d text-[clamp(40px,5vw,68px)] text-cocoa">{room.name}</h1>
          <p className="mt-1 text-cocoa/70">{room.desc}</p>
        </div>
        <div className="flex flex-wrap gap-2 l text-sm">
          <button onClick={() => setLights(!lights)} className="flex items-center gap-2 rounded-full border border-cocoa/20 bg-cream px-4 py-2">
            <span>Oven lights</span>
            <span className={`h-5 w-9 rounded-full p-0.5 transition-colors ${lights ? 'bg-cocoa' : 'bg-cocoa/20'}`}>
              <span className={`block h-4 w-4 rounded-full transition-transform ${lights ? 'translate-x-4 bg-butter' : 'bg-cream'}`} />
            </span>
          </button>
          <button onClick={() => setFresh(!fresh)} className="flex items-center gap-2 rounded-full border border-cocoa/20 bg-cream px-4 py-2">
            <span>Fresh batch</span>
            <span className={`h-5 w-9 rounded-full p-0.5 transition-colors ${fresh ? 'bg-cocoa' : 'bg-cocoa/20'}`}>
              <span className={`block h-4 w-4 rounded-full transition-transform ${fresh ? 'translate-x-4 bg-butter' : 'bg-cream'}`} />
            </span>
          </button>
          <a href="/bowl-room/" className="inline-flex items-center rounded-full bg-butter px-4 py-2 text-cocoa">
            Full WebGL Bowl Room →
          </a>
        </div>
      </div>

      <div className="relative aspect-[16/9] overflow-hidden rounded-2xl border border-cocoa/20 bg-cocoa">
        <img
          src={room.img}
          alt={room.name}
          className="h-full w-full object-cover transition-all duration-300"
          style={{ filter: lights ? 'none' : 'brightness(0.55) saturate(0.85)' }}
        />
        {roomCakes.map((c) => {
          const left = `${(c.tour_x || 0.5) * 100}%`
          const top = `${(c.tour_y || 0.5) * 100}%`
          const open = openId === c.id
          return (
            <div key={c.id} className="absolute" style={{ left, top }}>
              <button
                type="button"
                onClick={() => setOpenId(open ? null : c.id)}
                className="flex h-11 w-11 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full"
                aria-label={c.name}
              >
                <span className={`flex h-7 w-7 items-center justify-center rounded-full bg-cream shadow-lg transition-transform ${open ? 'scale-125' : 'hover:scale-110'}`}>
                  <span className="h-2.5 w-2.5 rounded-full bg-cocoa" />
                </span>
              </button>
              {open && (
                <div className="absolute left-6 bottom-6 z-10 w-64 rounded-2xl bg-cream/95 p-4 shadow-xl">
                  <h3 className="d text-2xl text-cocoa">{c.name}</h3>
                  <p className="mt-1.5 text-sm text-cocoa/80">{c.subtitle}</p>
                  <div className="mt-3 flex items-center justify-between">
                    <span className="l text-xl tnum text-cocoa">€{Number(c.price).toFixed(2)}</span>
                    <button
                      disabled={!fresh}
                      onClick={() => onAdd(c.id)}
                      className="rounded-full bg-cocoa px-4 py-1.5 text-xs text-cream l disabled:opacity-50"
                    >
                      {fresh ? 'Add to box' : 'Baked Friday'}
                    </button>
                  </div>
                </div>
              )}
            </div>
          )
        })}

        <div className="absolute bottom-4 left-1/2 flex -translate-x-1/2 gap-1.5 rounded-full bg-cream/95 p-1.5 l text-sm">
          {ROOMS.map((r, i) => (
            <button
              key={r.id}
              onClick={() => { setIdx(i); setOpenId(null) }}
              className={`rounded-full px-4 py-1.5 ${i === idx ? 'bg-cocoa text-cream' : 'text-cocoa hover:bg-cocoa/10'}`}
            >
              {r.name}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
