import { initializeApp, getApps } from 'firebase/app'
import {
  getAuth,
  GoogleAuthProvider,
  RecaptchaVerifier,
  signInWithPhoneNumber,
  signInWithPopup,
} from 'firebase/auth'

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY || '',
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN || '',
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID || '',
  appId: import.meta.env.VITE_FIREBASE_APP_ID || '',
}

export const isFirebaseConfigured = Boolean(
  firebaseConfig.apiKey && firebaseConfig.authDomain && firebaseConfig.projectId
)

export function getFirebaseAuth() {
  if (!isFirebaseConfigured) {
    throw new Error(
      'Firebase is not configured yet. Copy frontend/.env.example to frontend/.env and add your Firebase keys.'
    )
  }
  const app = getApps().length ? getApps()[0] : initializeApp(firebaseConfig)
  return getAuth(app)
}

export async function signInWithGoogle() {
  const auth = getFirebaseAuth()
  const provider = new GoogleAuthProvider()
  provider.setCustomParameters({ prompt: 'select_account' })
  const result = await signInWithPopup(auth, provider)
  const idToken = await result.user.getIdToken()
  return { idToken, firebaseUser: result.user }
}

export async function sendPhoneOtp(phoneNumber, containerId = 'recaptcha-container') {
  const auth = getFirebaseAuth()
  if (window._crumbRecaptcha) {
    try { window._crumbRecaptcha.clear() } catch {}
    window._crumbRecaptcha = null
  }
  const verifier = new RecaptchaVerifier(auth, containerId, { size: 'invisible' })
  window._crumbRecaptcha = verifier
  const confirmationResult = await signInWithPhoneNumber(auth, phoneNumber, verifier)
  return confirmationResult
}

export async function verifyPhoneOtp(confirmationResult, code) {
  const result = await confirmationResult.confirm(code)
  const idToken = await result.user.getIdToken()
  return { idToken, phoneNumber: result.user.phoneNumber || '' }
}
