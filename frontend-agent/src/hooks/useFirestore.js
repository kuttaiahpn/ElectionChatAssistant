import { useState, useEffect } from "react";
import { subscribeToMilestones } from "../services/firestoreService";

export function useMilestones(uid) {
  const [milestones, setMilestones] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!uid) {
      setMilestones([]);
      setLoading(false);
      return;
    }
    const unsubscribe = subscribeToMilestones(uid, (data) => {
      setMilestones(data);
      setLoading(false);
    });
    return () => unsubscribe();
  }, [uid]);

  return { milestones, loading };
}
