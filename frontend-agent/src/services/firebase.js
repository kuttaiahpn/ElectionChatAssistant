import { initializeApp } from "firebase/app";
import { getAuth, signInAnonymously, onAuthStateChanged } from "firebase/auth";
import { getFirestore } from "firebase/firestore";
import { getFunctions } from "firebase/functions";

// Firebase web config — these keys are safe to expose publicly.
// Access is controlled by Firestore security rules and Auth authorized domains.
const firebaseConfig = {
  apiKey: "AIzaSyCJP7F1wqBloDvt54u1bLxGOwcjMJrj0fc",
  authDomain: "pwvirtualweek2.firebaseapp.com",
  projectId: "pwvirtualweek2",
  storageBucket: "pwvirtualweek2.firebasestorage.app",
  messagingSenderId: "526916715199",
  appId: "1:526916715199:web:706e83264ba634c1073c0a"
};

export const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getFirestore(app, "voteragent");
export const functions = getFunctions(app, "us-central1");
