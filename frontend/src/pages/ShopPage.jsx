import React, { useEffect, useMemo, useState } from 'react'
import CakeCard from '../components/CakeCard.jsx'

export default function ShopPage({ categories, cakes, initialCategory = '', onOpenDetail, onAdd }) {
  const [cat, setCat] = useState(initialCategory)
  const [dietary, setDietary] = useState('')
  const [q, setQ] = useState('')
  const [sort, setSort] = useState('featured')

  useEffect(() => {
    setCat(initialCategory || '')
  }, [initialCategory])

  const filtered = useMemo(() => {
    let list = [...cakes]
    if (cat) list = list.filter((c) => c.category_slug === cat)
    if (dietary) list = list.filter((c) => c.dietary === dietary)
    if (q.trim()) {
      const needle = q.trim().toLowerCase()
      list = list.filter((c) =>
        `${c.name} ${c.subtitle} ${c.flavor} ${c.description}`.toLowerCase().includes(needle)
      )
    }
    if (sort === 'price_asc') list.sort((a, b) => a.price - b.price)
    if (sort === 'price_desc') list.sort((a, b) => b.price - a.price)
    if (sort === 'featured') list.sort((a, b) => Number(b.is_featured) - Number(a.is_featured))
    return list
  }, [cakes, cat, dietary, q, sort])

  return (
    <div className="mx-auto max-w-[1360px] px-5 py-10 lg:px-7">
      <div className="border-b border-cocoa/20 pb-7">
        <h1 className="d text-[clamp(44px,6vw,84px)] text-cocoa">The counter</h1>
        <div className="mt-6 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap gap-1.5 l text-[13.5px]">
            <button
              onClick={() => setCat('')}
              className={`h-9 rounded-full border px-4 ${cat === '' ? 'border-cocoa bg-cocoa text-cream' : 'border-cocoa/20 bg-cream text-cocoa'}`}
            >
              All cakes
            </button>
            {categories.map((c) => (
              <button
                key={c.id}
                onClick={() => setCat(c.slug)}
                className={`h-9 rounded-full border px-4 ${cat === c.slug ? 'border-cocoa bg-cocoa text-cream' : 'border-cocoa/20 bg-cream text-cocoa'}`}
              >
                {c.name}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap gap-2">
            <input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Search flavor or cake…"
              className="h-9 rounded-full border border-cocoa/20 bg-cream px-4 text-sm"
            />
            <select
              value={dietary}
              onChange={(e) => setDietary(e.target.value)}
              className="h-9 rounded-full border border-cocoa/20 bg-cream px-3.5 text-sm"
            >
              <option value="">Any dietary</option>
              <option value="classic">Classic</option>
              <option value="eggless">Eggless</option>
              <option value="vegan">Vegan</option>
              <option value="gluten_free">Gluten-Free</option>
            </select>
            <select
              value={sort}
              onChange={(e) => setSort(e.target.value)}
              className="h-9 rounded-full border border-cocoa/20 bg-cream px-3.5 text-sm"
            >
              <option value="featured">Featured</option>
              <option value="price_asc">Price: low to high</option>
              <option value="price_desc">Price: high to low</option>
            </select>
          </div>
        </div>
      </div>

      {filtered.length ? (
        <div className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {filtered.map((cake) => (
            <CakeCard key={cake.id} cake={cake} onOpenDetail={onOpenDetail} onAdd={onAdd} />
          ))}
        </div>
      ) : (
        <div className="py-16">
          <div className="d text-4xl text-cocoa">No cakes matched.</div>
          <p className="mt-2 text-cocoa/70">Try clearing your search or choosing another category.</p>
          <button
            onClick={() => { setCat(''); setDietary(''); setQ('') }}
            className="mt-4 h-10 rounded-full bg-cocoa px-5 text-sm text-cream l"
          >
            Reset filters
          </button>
        </div>
      )}
    </div>
  )
}
