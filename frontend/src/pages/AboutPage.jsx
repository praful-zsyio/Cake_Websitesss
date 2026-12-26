import React from 'react'
import { BAKERY_INFO, SITE_IMAGES } from '../data/assets.js'

export default function AboutPage({ navigate }) {
  return (
    <div className="mx-auto max-w-[1360px] px-5 py-12 lg:px-7">
      <h1 className="d text-[clamp(50px,7vw,96px)] text-cocoa">About the room</h1>
      <div className="mt-7 grid gap-10 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="max-w-[60ch] space-y-4 text-[17.5px] leading-relaxed text-cocoa/85">
          <p>Crumb Room started with one deck oven, a stainless workbench, and a stubborn rule: every sponge, curd, and ganache is mixed from scratch the same morning it goes on the counter.</p>
          <p>Visit us at <strong>{BAKERY_INFO.address}</strong>. No premixes, no shortening frostings, and no cakes sitting in a chiller all week.</p>
          <div className="flex flex-wrap gap-2.5 pt-3">
            <button onClick={() => navigate('shop')} className="h-11 rounded-full bg-cocoa px-6 text-sm text-cream l">Shop cakes</button>
            <button onClick={() => navigate('tour')} className="h-11 rounded-full border border-cocoa/20 bg-cream px-6 text-sm text-cocoa l">Take the interactive tour</button>
          </div>
        </div>
        <div className="aspect-[4/3] overflow-hidden rounded-2xl border border-cocoa/20">
          <img src={SITE_IMAGES.aboutTable} alt="Bakery cake table" className="h-full w-full object-cover" />
        </div>
      </div>
    </div>
  )
}
