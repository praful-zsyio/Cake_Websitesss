import React, { useState } from 'react'
import {
  isFirebaseConfigured,
  sendPhoneOtp,
  signInWithGoogle,
  verifyPhoneOtp,
} from '../firebase.js'

export default function AuthModal({ open, user, onClose, onAuthSuccess, onLogout }) {
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({ username: '', email: '', password: '' })
  const [phone, setPhone] = useState('+91')
  const [otp, setOtp] = useState('')
  const [confirmObj, setConfirmObj] = useState(null)
  const [err, setErr] = useState('')
  const [info, setInfo] = useState('')
  const [busy, setBusy] = useState(false)

  if (!open) return null

  const submit = async (e) => {
    e.preventDefault()
    setErr('')
    setBusy(true)
    try {
      const payload =
        mode === 'login'
          ? { username: form.username.trim(), password: form.password }
          : {
              username: form.username.trim(),
              email: form.email.trim(),
              password: form.password,
            }
      const r = await fetch(`/api/auth/${mode}/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      const text = await r.text()
      let d = {}
      try {
        d = text ? JSON.parse(text) : {}
      } catch {
        d = { error: 'Server returned an unexpected response.' }
      }
      if (!r.ok) {
        setErr(d.error || 'Authentication failed.')
        return
      }
      onAuthSuccess(d)
      setForm({ username: '', email: '', password: '' })
      onClose()
    } catch {
      setErr('Could not reach backend server. Make sure Django is running on port 8000.')
    } finally {
      setBusy(false)
    }
  }

  const handleGoogle = async () => {
    setErr('')
    setBusy(true)
    try {
      const { idToken } = await signInWithGoogle()
      const r = await fetch('/api/auth/google/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id_token: idToken }),
      })
      const d = await r.json()
      if (!r.ok) {
        setErr(d.error || 'Google sign-in failed on server.')
        return
      }
      onAuthSuccess(d)
      onClose()
    } catch (e) {
      setErr(e?.message || 'Google sign-in cancelled or failed.')
    } finally {
      setBusy(false)
    }
  }

  const handleSendOtp = async () => {
    setErr(''); setInfo(''); setBusy(true)
    try {
      const confirmation = await sendPhoneOtp(phone.trim(), 'recaptcha-container')
      setConfirmObj(confirmation)
      setInfo('OTP sent via Firebase SMS. Enter the 6-digit code below.')
    } catch (e) {
      setErr(e?.message || 'Could not send OTP.')
    } finally {
      setBusy(false)
    }
  }

  const handleVerifyOtp = async () => {
    if (!confirmObj) return
    setErr(''); setInfo(''); setBusy(true)
    try {
      const { idToken, phoneNumber } = await verifyPhoneOtp(confirmObj, otp.trim())
      const verifyToken = import.meta.env.VITE_FIREBASE_PHONE_VERIFICATION_TOKEN || ''
      const r = await fetch('/api/auth/phone/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(verifyToken ? { 'X-Firebase-Phone-Token': verifyToken } : {}),
        },
        body: JSON.stringify({ id_token: idToken, phone_number: phoneNumber || phone.trim() }),
      })
      const d = await r.json()
      if (!r.ok) {
        setErr(d.error || 'Phone verification failed on server.')
        return
      }
      onAuthSuccess(d)
      setConfirmObj(null); setOtp('')
      onClose()
    } catch (e) {
      setErr(e?.message || 'Invalid OTP code.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-cocoa/35 p-4" onClick={onClose}>
      <div
        className="w-full max-w-sm rounded-2xl border border-cocoa/20 bg-cream p-6"
        onClick={(e) => e.stopPropagation()}
      >
        {user ? (
          <div>
            <h2 className="d text-3xl text-cocoa">{user.username}</h2>
            <p className="mt-1 text-sm text-cocoa/70">Role: <strong className="l uppercase">{user.role}</strong></p>
            <p className="mt-1 text-xs text-cocoa/60">{user.email}</p>
            <button
              type="button"
              onClick={() => { onLogout(); onClose() }}
              className="mt-5 h-11 w-full rounded-full bg-cocoa text-sm text-cream l hover:bg-black"
            >
              Sign out
            </button>
          </div>
        ) : (
          <form onSubmit={submit}>
            <h2 className="d text-3xl text-cocoa">{mode === 'login' ? 'Sign in' : 'Join'}</h2>
            <p className="mt-1 text-xs text-cocoa/65">JWT Bearer auth with RBAC role claims</p>
            {err && <div className="mt-3 rounded-lg bg-red-100 px-3 py-2 text-xs text-red-800">{err}</div>}
            <div className="mt-4 space-y-3">
              <input
                required
                placeholder={mode === 'login' ? 'Username or email' : 'Username'}
                value={form.username}
                onChange={(e) => setForm({ ...form, username: e.target.value })}
                className="w-full rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm"
              />
              {mode === 'register' && (
                <input
                  required
                  type="email"
                  placeholder="Email"
                  value={form.email}
                  onChange={(e) => setForm({ ...form, email: e.target.value })}
                  className="w-full rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm"
                />
              )}
              <input
                required
                type="password"
                minLength={6}
                placeholder="Password (min 6 chars)"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                className="w-full rounded-xl border border-cocoa/20 bg-paper px-3.5 py-2.5 text-sm"
              />
            </div>
            <button disabled={busy} type="submit" className="mt-4 h-11 w-full rounded-full bg-cocoa text-sm text-cream l hover:bg-black disabled:opacity-50">
              {busy ? 'Please wait…' : mode === 'login' ? 'Sign in' : 'Create account'}
            </button>
            <div className="my-3 flex items-center gap-2 text-xs text-cocoa/50">
              <span className="h-px flex-1 bg-cocoa/20" />
              <span>or</span>
              <span className="h-px flex-1 bg-cocoa/20" />
            </div>
            <button
              disabled={busy}
              type="button"
              onClick={handleGoogle}
              className="flex h-11 w-full items-center justify-center gap-2 rounded-full border border-cocoa/25 bg-paper text-sm text-cocoa l hover:bg-cocoa/10 disabled:opacity-50"
            >
              <span>G</span>
              <span>Continue with Google</span>
            </button>
            {!isFirebaseConfigured && (
              <p className="mt-1.5 text-center text-[11px] text-cocoa/55">
                Add keys in <code>frontend/.env</code> to enable Google &amp; Phone OTP
              </p>
            )}
            <div className="mt-3 border-t border-cocoa/15 pt-3">
              <div className="mb-1.5 text-xs l text-cocoa">Phone verification (Firebase OTP)</div>
              {info && <div className="mb-2 rounded-lg bg-butter/60 px-3 py-1.5 text-[11px] text-cocoa">{info}</div>}
              <div className="flex gap-2">
                <input
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  placeholder="+919876543210"
                  className="flex-1 rounded-xl border border-cocoa/20 bg-paper px-3 py-2 text-xs"
                />
                <button
                  disabled={busy}
                  type="button"
                  onClick={handleSendOtp}
                  className="rounded-full bg-butter px-3.5 text-xs text-cocoa l disabled:opacity-50"
                >
                  Send OTP
                </button>
              </div>
              {confirmObj && (
                <div className="mt-2 flex gap-2">
                  <input
                    value={otp}
                    onChange={(e) => setOtp(e.target.value)}
                    placeholder="6-digit OTP"
                    className="flex-1 rounded-xl border border-cocoa/20 bg-paper px-3 py-2 text-xs"
                  />
                  <button
                    disabled={busy}
                    type="button"
                    onClick={handleVerifyOtp}
                    className="rounded-full bg-cocoa px-3.5 text-xs text-cream l disabled:opacity-50"
                  >
                    Verify
                  </button>
                </div>
              )}
              <div id="recaptcha-container" />
            </div>
            <button
              type="button"
              onClick={() => setMode(mode === 'login' ? 'register' : 'login')}
              className="mt-2.5 w-full text-xs text-cocoa/70 underline"
            >
              {mode === 'login' ? 'Need an account? Create one' : 'Already have an account? Sign in'}
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
