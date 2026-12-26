import React, { useEffect, useState } from 'react'
import Navbar from './components/Navbar.jsx'
import Footer from './components/Footer.jsx'
import BoxDrawer from './components/BoxDrawer.jsx'
import RagModal from './components/RagModal.jsx'
import AuthModal from './components/AuthModal.jsx'
import HomePage from './pages/HomePage.jsx'
import ShopPage from './pages/ShopPage.jsx'
import CakeDetailPage from './pages/CakeDetailPage.jsx'
import TourPage from './pages/TourPage.jsx'
import CustomOrdersPage from './pages/CustomOrdersPage.jsx'
import TrackOrderPage from './pages/TrackOrderPage.jsx'
import CheckoutPage from './pages/CheckoutPage.jsx'
import AboutPage from './pages/AboutPage.jsx'
import ContactPage from './pages/ContactPage.jsx'

export default function App() {
  const [page, setPage] = useState('home')
  const [selectedCat, setSelectedCat] = useState('')
  const [selectedSlug, setSelectedSlug] = useState('')
  const [categories, setCategories] = useState([])
  const [cakes, setCakes] = useState([])
  const [cart, setCart] = useState({ items: [], count: 0, subtotal: 0, discount: 0, total: 0 })
  const [badgePop, setBadgePop] = useState(false)
  const [boxOpen, setBoxOpen] = useState(false)
  const [ragOpen, setRagOpen] = useState(false)
  const [authOpen, setAuthOpen] = useState(false)
  const [token, setToken] = useState(() => localStorage.getItem('cr_access') || '')
  const [user, setUser] = useState(null)

  const navigate = (nextPage, categorySlug = '') => {
    setPage(nextPage)
    setSelectedCat(categorySlug)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const openDetail = (slug) => {
    setSelectedSlug(slug)
    setPage('detail')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const loadCart = async () => {
    const r = await fetch('/api/cart/')
    if (r.ok) setCart(await r.json())
  }

  useEffect(() => {
    fetch('/api/categories/').then((r) => r.json()).then((d) => setCategories(d.categories || [])).catch(() => { })
    fetch('/api/cakes/').then((r) => r.json()).then((d) => setCakes(d.cakes || [])).catch(() => { })
    loadCart()
  }, [])

  useEffect(() => {
    if (!token) { setUser(null); return }
    fetch('/api/auth/me/', { headers: { Authorization: `Bearer ${token}` } })
      .then((r) => (r.ok ? r.json() : null))
      .then((u) => setUser(u))
      .catch(() => setUser(null))
  }, [token])

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'Escape') {
        setBoxOpen(false)
        setRagOpen(false)
        setAuthOpen(false)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const addToBox = async (cakeId, cakeNote = '') => {
    const r = await fetch('/api/cart/add/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ cake_id: cakeId, quantity: 1, cake_note: cakeNote }),
    })
    if (r.ok) {
      setCart(await r.json())
      setBadgePop(true)
      setTimeout(() => setBadgePop(false), 450)
    }
  }

  const updateQty = async (itemId, quantity) => {
    const r = await fetch('/api/cart/update/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ item_id: itemId, quantity }),
    })
    if (r.ok) setCart(await r.json())
  }

  const applyCoupon = async (code) => {
    const r = await fetch('/api/cart/coupon/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code }),
    })
    const d = await r.json()
    if (!r.ok) return { ok: false, error: d.error }
    setCart(d)
    return { ok: true }
  }

  return (
    <div className="min-h-screen bg-paper text-black">
      <Navbar
        page={page}
        navigate={navigate}
        cartCount={cart.count || 0}
        badgePop={badgePop}
        user={user}
        onOpenBox={() => { setBoxOpen(true); loadCart() }}
        onOpenAuth={() => setAuthOpen(true)}
        onOpenRag={() => setRagOpen(true)}
      />

      <main>
        {page === 'home' && (
          <HomePage
            categories={categories}
            cakes={cakes}
            navigate={navigate}
            onOpenDetail={openDetail}
            onAdd={addToBox}
            onOpenRag={() => setRagOpen(true)}
          />
        )}
        {page === 'shop' && (
          <ShopPage
            categories={categories}
            cakes={cakes}
            initialCategory={selectedCat}
            onOpenDetail={openDetail}
            onAdd={addToBox}
          />
        )}
        {page === 'detail' && (
          <CakeDetailPage slug={selectedSlug} navigate={navigate} onAdd={addToBox} />
        )}
        {page === 'tour' && <TourPage cakes={cakes} onAdd={addToBox} />}
        {page === 'custom' && <CustomOrdersPage />}
        {page === 'orders' && <TrackOrderPage />}
        {page === 'checkout' && (
          <CheckoutPage cart={cart} onOrderPlaced={loadCart} navigate={navigate} />
        )}
        {page === 'about' && <AboutPage navigate={navigate} />}
        {page === 'contact' && <ContactPage />}
      </main>

      <Footer navigate={navigate} />

      <BoxDrawer
        open={boxOpen}
        cart={cart}
        onClose={() => setBoxOpen(false)}
        onUpdateQty={updateQty}
        onApplyCoupon={applyCoupon}
        onCheckout={() => { setBoxOpen(false); navigate('checkout') }}
      />

      <RagModal open={ragOpen} onClose={() => setRagOpen(false)} />

      <AuthModal
        open={authOpen}
        user={user}
        onClose={() => setAuthOpen(false)}
        onAuthSuccess={(d) => {
          localStorage.setItem('cr_access', d.access_token)
          setToken(d.access_token)
          setUser(d.user)
        }}
        onLogout={() => {
          localStorage.removeItem('cr_access')
          setToken('')
          setUser(null)
        }}
      />
    </div>
  )
}
