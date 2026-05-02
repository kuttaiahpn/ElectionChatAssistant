import { initializeApp } from "firebase/app";
import { getAuth, signInAnonymously, onAuthStateChanged } from "firebase/auth";
import { getFirestore } from "firebase/firestore";
import { getFunctions } from "firebase/functions";

// Replace with your Firebase config when available
const firebaseConfig = {
  apiKey: "PLACEHOLDER_API_KEY",
  authDomain: "election-assistant.firebaseapp.com",
  projectId: "election-assistant",
  storageBucket: "election-assistant.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456789:web:abcdef123456"
};

export const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getFirestore(app);
export const functions = getFunctions(app);
