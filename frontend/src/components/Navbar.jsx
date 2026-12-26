import React from 'react'

const NAV_ITEMS = [
  { id: 'home', label: 'Home' },
  { id: 'shop', label: 'Cakes' },
  { id: 'tour', label: 'Shop Tour' },
  { id: 'custom', label: 'Custom Orders' },
  { id: 'orders', label: 'Track Order' },
  { id: 'about', label: 'About' },
  { id: 'contact', label: 'Contact' },
]

export default function Navbar({
  page,
  navigate,
  cartCount,
  badgePop,
  user,
  onOpenBox,
  onOpenAuth,
  onOpenRag,
}) {
  return (
    <header className="sticky top-0 z-40 border-b border-cocoa/20 bg-paper/95">
      <div className="mx-auto flex max-w-[1360px] items-center justify-between gap-4 px-5 py-3.5 lg:px-7">
        <button
          type="button"
          onClick={() => navigate('home')}
          className="d whitespace-nowrap text-[26px] text-cocoa lg:text-[28px]"
          style={{ fontStretch: '72%' }}
        >
          Crumb Room
        </button>

        {/* Reference centered cream pill navigation */}
        <nav
          aria-label="Primary"
          className="hidden items-center gap-1 rounded-full border border-cocoa/20 bg-cream p-1 l lg:flex"
        >
          {NAV_ITEMS.map((item) => {
            const active = page === item.id || (item.id === 'shop' && page === 'detail')
            return (
              <button
                key={item.id}
                type="button"
                aria-current={active ? 'page' : undefined}
                onClick={() => navigate(item.id)}
                className={`inline-flex h-9 items-center rounded-full px-[18px] text-[14px] transition-colors ${
                  active ? 'bg-cocoa text-cream' : 'text-cocoa hover:bg-cocoa/10'
                }`}
              >
                {item.label}
              </button>
            )
          })}
        </nav>

        <div className="flex items-center gap-2.5">
          <button
            type="button"
            onClick={onOpenRag}
            className="hidden h-10 items-center rounded-full border border-cocoa/20 bg-cream px-4 text-[13.5px] text-cocoa l hover:bg-cocoa/10 sm:inline-flex"
          >
            RAG AI
          </button>
          <a
            href="/bowl-room/"
            className="hidden h-10 items-center rounded-full border border-cocoa/20 bg-cream px-4 text-[13.5px] text-cocoa l hover:bg-cocoa/10 sm:inline-flex"
          >
            Bowl Room
          </a>
          <button
            type="button"
            onClick={onOpenAuth}
            className="hidden h-10 items-center rounded-full border border-cocoa/20 bg-cream px-4 text-[13.5px] text-cocoa l hover:bg-cocoa/10 sm:inline-flex"
          >
            {user ? `${user.username}` : 'Account'}
          </button>
          <button
            type="button"
            onClick={onOpenBox}
            aria-label="Open bag"
            className="inline-flex h-11 items-center gap-2.5 rounded-full bg-cocoa pl-[18px] pr-2 text-[14px] text-cream l hover:bg-black"
          >
            <span>Your box</span>
            <span
              className={`inline-flex h-7 w-7 items-center justify-center rounded-full bg-butter text-[13.5px] text-cocoa tnum transition-transform duration-300 ${
                badgePop ? 'scale-125' : 'scale-100'
              }`}
            >
              {cartCount}
            </span>
          </button>
        </div>
      </div>

      {/* Compact scrollable nav row on mobile/tablet */}
      <div className="flex gap-1.5 overflow-x-auto border-t border-cocoa/15 px-4 py-2 l lg:hidden">
        {NAV_ITEMS.map((item) => {
          const active = page === item.id || (item.id === 'shop' && page === 'detail')
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => navigate(item.id)}
              className={`h-9 shrink-0 rounded-full border px-4 text-[13px] ${
                active
                  ? 'border-cocoa bg-cocoa text-cream'
                  : 'border-cocoa/20 bg-cream text-cocoa'
              }`}
            >
              {item.label}
            </button>
          )
        })}
        <a
          href="/bowl-room/"
          className="inline-flex h-9 shrink-0 items-center rounded-full border border-cocoa/20 bg-cream px-4 text-[13px] text-cocoa"
        >
          Bowl Room
        </a>
        <button
          type="button"
          onClick={onOpenRag}
          className="h-9 shrink-0 rounded-full border border-cocoa/20 bg-butter px-4 text-[13px] text-cocoa"
        >
          RAG AI
        </button>
      </div>
    </header>
  )
}
