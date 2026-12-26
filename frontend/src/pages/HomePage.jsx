import React from 'react'
import CakeCard from '../components/CakeCard.jsx'
import { AI_GALLERY, BAKERY_INFO, SITE_IMAGES } from '../data/assets.js'

export default function HomePage({ categories, cakes, navigate, onOpenDetail, onAdd, onOpenRag }) {
  const featured = cakes.filter((c) => c.is_featured).slice(0, 6)
  return (
    <>
      <section className="border-b border-cocoa/20 py-10 lg:py-14">
        <div className="mx-auto grid max-w-[1360px] gap-9 px-5 lg:grid-cols-[1.05fr_1.15fr] lg:items-end lg:px-7">
          <div>
            <h1 className="d text-[clamp(54px,7.6vw,118px)] text-cocoa">Baked hot.<br />Cut clean.</h1>
            <p className="mt-5 max-w-[44ch] text-[18px] leading-relaxed text-cocoa/70">
              Small-batch layer cakes, burnt Basque rounds, and eggless seasonal bakes made from scratch every morning for pickup or local delivery.
            </p>
            <div className="mt-7 flex flex-wrap gap-2.5">
              <button onClick={() => navigate('shop')} className="h-11 rounded-full bg-cocoa px-6 text-sm text-cream l hover:bg-black">
                Shop all cakes
              </button>
              <button onClick={() => navigate('tour')} className="h-11 rounded-full bg-butter px-6 text-sm text-cocoa l hover:brightness-95">
                Enter interactive tour
              </button>
              <button onClick={() => navigate('custom')} className="h-11 rounded-full border border-cocoa/20 bg-cream px-6 text-sm text-cocoa l hover:bg-cocoa/10">
                Custom orders
              </button>
            </div>
          </div>
          <div className="relative aspect-[16/11] overflow-hidden rounded-2xl border border-cocoa/20 bg-cream">
            <img
              src={SITE_IMAGES.heroCake}
              alt="Midnight Fudge chocolate cake"
              className="h-full w-full object-cover"
            />
            <div className="absolute bottom-4 left-4 rounded-full border border-cocoa/20 bg-cream px-4 py-2 text-[13.5px] l text-cocoa">
              {BAKERY_INFO.address} · {BAKERY_INFO.hours}
            </div>
          </div>
        </div>
      </section>

      <section className="border-b border-cocoa/20 py-14">
        <div className="mx-auto max-w-[1360px] px-5 lg:px-7">
          <div className="mb-7 flex flex-wrap items-baseline justify-between gap-4">
            <h2 className="d text-[clamp(34px,4vw,56px)] text-cocoa">Browse by counter</h2>
            <button onClick={() => navigate('shop')} className="border-b border-cocoa text-sm l">View full menu →</button>
          </div>
          <div className="grid border-l border-t border-cocoa/20 sm:grid-cols-2 lg:grid-cols-5">
            {categories.map((cat) => (
              <button
                key={cat.id}
                type="button"
                onClick={() => navigate('shop', cat.slug)}
                className="border-b border-r border-cocoa/20 bg-cream p-5 text-left transition-colors hover:bg-butter"
              >
                <div className="l text-base text-cocoa">{cat.name}</div>
                <div className="mt-1.5 text-[13.5px] text-cocoa/65">{cat.description}</div>
              </button>
            ))}
          </div>
        </div>
      </section>

      <section className="border-b border-cocoa/20 py-14">
        <div className="mx-auto max-w-[1360px] px-5 lg:px-7">
          <div className="mb-7 flex flex-wrap items-baseline justify-between gap-4">
            <h2 className="d text-[clamp(34px,4vw,56px)] text-cocoa">House picks</h2>
            <span className="text-sm l text-cocoa/65">Use code FRESH10 at checkout</span>
          </div>
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {featured.map((cake) => (
              <CakeCard key={cake.id} cake={cake} onOpenDetail={onOpenDetail} onAdd={onAdd} />
            ))}
          </div>
        </div>
      </section>

      <section className="bg-cream py-14">
        <div className="mx-auto grid max-w-[1360px] items-center gap-8 px-5 lg:grid-cols-[1.2fr_1fr] lg:px-7">
          <div>
            <h2 className="d text-[clamp(38px,4.8vw,68px)] text-cocoa">Walk inside before you order.</h2>
            <p className="mt-4 max-w-[48ch] text-cocoa/70">
              Explore the interactive four-room cake shop tour, ask the RAG assistant for allergen and flavor advice, or open the standalone Bowl Room WebGL walkthrough.
            </p>
            <div className="mt-6 flex flex-wrap gap-2.5">
              <button onClick={() => navigate('tour')} className="h-11 rounded-full bg-cocoa px-6 text-sm text-cream l hover:bg-black">
                Open cake shop tour
              </button>
              <button onClick={onOpenRag} className="h-11 rounded-full bg-butter px-6 text-sm text-cocoa l">
                Ask RAG assistant
              </button>
              <a href="/bowl-room/" className="inline-flex h-11 items-center rounded-full border border-cocoa/20 bg-paper px-6 text-sm text-cocoa l hover:bg-cocoa/10">
                Open Bowl Room 3D
              </a>
            </div>
          </div>
          <div className="aspect-[16/10] overflow-hidden rounded-2xl border border-cocoa/20">
            <img
              src={SITE_IMAGES.pastryCounter}
              alt="Pastry counter slices"
              className="h-full w-full object-cover"
            />
          </div>
        </div>
      </section>

      <section className="border-t border-cocoa/20 py-14">
        <div className="mx-auto max-w-[1360px] px-5 lg:px-7">
          <div className="mb-7 flex flex-wrap items-baseline justify-between gap-4">
            <h2 className="d text-[clamp(34px,4vw,56px)] text-cocoa">Studio gallery</h2>
            <span className="text-sm l text-cocoa/65">URL-format AI &amp; editorial cake assets</span>
          </div>
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {AI_GALLERY.map((item) => (
              <figure key={item.title} className="overflow-hidden rounded-2xl border border-cocoa/20 bg-cream">
                <div className="aspect-[4/3] overflow-hidden bg-paper">
                  <img src={item.url} alt={item.title} loading="lazy" className="h-full w-full object-cover" />
                </div>
                <figcaption className="p-4">
                  <div className="d text-xl text-cocoa">{item.title}</div>
                  <p className="mt-1 text-xs text-cocoa/70">{item.caption}</p>
                </figcaption>
              </figure>
            ))}
          </div>
        </div>
      </section>
    </>
  )
}
