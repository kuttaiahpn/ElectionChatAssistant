import { doc, setDoc, getDoc, collection, onSnapshot, query, orderBy } from "firebase/firestore";
import { db } from "./firebase";

export const createUserProfile = async (uid, data) => {
  const userRef = doc(db, "users", uid);
  await setDoc(userRef, {
    uid,
    createdAt: new Date(),
    updatedAt: new Date(),
    onboarding_complete: true,
    ...data
  }, { merge: true });
};

export const subscribeToMilestones = (uid, callback) => {
  if (!uid) return () => {};
  const q = query(
    collection(db, `users/${uid}/milestones`),
    orderBy("order", "asc")
  );
  return onSnapshot(q, (snapshot) => {
    const milestones = snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() }));
    callback(milestones);
  });
};
