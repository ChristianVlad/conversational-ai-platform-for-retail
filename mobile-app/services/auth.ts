// services/auth.ts
import {
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
  signInAnonymously,
  signOut,
  onAuthStateChanged,
  User,
  GoogleAuthProvider,
  signInWithCredential,
  UserCredential,
} from 'firebase/auth';

import { fireBaseAuth } from '../config/firebaseConfig'; // tu instancia única de auth

// Iniciar sesión con email/contraseña
export const loginWithEmail = (email: string, password: string): Promise<UserCredential> =>
  signInWithEmailAndPassword(fireBaseAuth, email, password);

// Registrar nuevo usuario
export const registerWithEmail = (email: string, password: string): Promise<UserCredential> =>
  createUserWithEmailAndPassword(fireBaseAuth, email, password);

// Login anónimo
export const loginAnonymously = (): Promise<UserCredential> =>
  signInAnonymously(fireBaseAuth);

// Logout
export const logout = (): Promise<void> =>
  signOut(fireBaseAuth);

// Listener para auth state
export const onAuthChange = (callback: (user: User | null) => void) =>
  onAuthStateChanged(fireBaseAuth, callback);

// Login con Google
export const signInWithGoogle = (idToken: string, accessToken: string): Promise<UserCredential> => {
  const credential = GoogleAuthProvider.credential(idToken, accessToken);
  return signInWithCredential(fireBaseAuth, credential);
};
