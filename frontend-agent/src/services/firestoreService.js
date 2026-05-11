import { doc, setDoc, getDoc, collection, onSnapshot, query, orderBy, writeBatch } from "firebase/firestore";
import { db } from "./firebase";

// Karnataka-specific milestone templates per persona
const MILESTONE_TEMPLATES = {
  first_time_voter: [
    { milestone_id: "voter_registration", title: "Register to Vote", description: "The crucial first step to participate in the election process.", order: 1, status: "not_started", tips: ["Check eligibility on the NVSP portal.", "Visit your nearest BLO or Election Office.", "You can also register online at voters.eci.gov.in."], documents_needed: ["Aadhaar Card", "Proof of Address (Utility Bill or Rental Agreement)"] },
    { milestone_id: "voter_id_card", title: "Obtain Your Voter ID Card (EPIC)", description: "Your official identification for voting in Karnataka.", order: 2, status: "not_started", tips: ["Track application on NVSP portal.", "Collect from your BLO or election office.", "Verify all details are correct upon receipt."], documents_needed: ["Application receipt", "Aadhaar Card"] },
    { milestone_id: "know_your_constituency", title: "Understand Your Constituency", description: "Learn about your Karnataka electoral district and candidates.", order: 3, status: "not_started", tips: ["Use the ECI website to find your constituency.", "Research candidates and their manifestos.", "Attend local candidate forums."], documents_needed: [] },
    { milestone_id: "polling_station_locator", title: "Locate Your Polling Station", description: "Find your assigned polling booth in Karnataka.", order: 4, status: "not_started", tips: ["Use the Voter Helpline App or voters.eci.gov.in.", "Check your voter slip for the booth address.", "Visit the booth location beforehand."], documents_needed: ["Voter ID / Voter Slip"] },
    { milestone_id: "documents_preparation", title: "Prepare Voting Documents", description: "Gather all IDs required on election day.", order: 5, status: "not_started", tips: ["Keep your EPIC card safe and accessible.", "Carry an alternative photo ID as backup.", "Bring originals, not photocopies."], documents_needed: ["EPIC Card", "Alternative Photo ID (Aadhaar, Passport, DL)"] },
    { milestone_id: "polling_day_prep", title: "Plan for Polling Day", description: "Ensure a smooth voting experience.", order: 6, status: "not_started", tips: ["Check polling hours (typically 7 AM to 6 PM).", "Plan your transport to the booth.", "Avoid peak hours if possible."], documents_needed: [] },
    { milestone_id: "cast_your_vote", title: "Cast Your Vote", description: "Exercise your democratic right at the polling station.", order: 7, status: "not_started", tips: ["Follow instructions from polling officers.", "Maintain secrecy of your ballot.", "Get the indelible ink mark on your finger."], documents_needed: ["EPIC Card", "Alternative Photo ID"] },
    { milestone_id: "post_voting", title: "Reflect & Follow Up", description: "Stay informed about election results.", order: 8, status: "not_started", tips: ["Encourage others to vote.", "Follow official ECI results.", "Stay engaged in the democratic process."], documents_needed: [] },
  ],
  returning_voter: [
    { milestone_id: "voter_registration", title: "Verify Your Registration", description: "Confirm your details are accurate and up-to-date.", order: 1, status: "not_started", tips: ["Check details on voters.eci.gov.in.", "Update address if you've moved.", "Verify name spelling."], documents_needed: ["Previous EPIC Card", "New Address Proof (if moved)"] },
    { milestone_id: "voter_id_card", title: "Check EPIC Validity", description: "Ensure your Voter ID is valid and undamaged.", order: 2, status: "not_started", tips: ["Inspect card for damage.", "Apply for a replacement if lost.", "Update details if changed."], documents_needed: ["Current EPIC Card"] },
    { milestone_id: "know_your_constituency", title: "Review Candidates", description: "Review the new candidates for this election cycle.", order: 3, status: "not_started", tips: ["Compare candidate manifestos.", "Attend town halls.", "Check affidavits on ECI portal."], documents_needed: [] },
    { milestone_id: "polling_station_locator", title: "Confirm Polling Station", description: "Verify — your station may have changed since last election.", order: 4, status: "not_started", tips: ["Check on the Voter Helpline App.", "Booth locations can change between elections."], documents_needed: ["Voter Slip"] },
    { milestone_id: "documents_preparation", title: "Prepare Documents", description: "Gather required identification for election day.", order: 5, status: "not_started", tips: ["Ensure EPIC is accessible.", "Carry backup ID."], documents_needed: ["EPIC Card", "Backup Photo ID"] },
    { milestone_id: "polling_day_prep", title: "Plan Polling Day", description: "Plan your schedule based on past experience.", order: 6, status: "not_started", tips: ["Go during off-peak hours.", "Bring family/friends along."], documents_needed: [] },
    { milestone_id: "cast_your_vote", title: "Cast Your Vote", description: "Confidently exercise your right.", order: 7, status: "not_started", tips: ["Follow all booth procedures.", "Report any irregularities.", "Maintain ballot secrecy."], documents_needed: ["EPIC Card"] },
    { milestone_id: "post_voting", title: "Stay Engaged", description: "Follow results and hold representatives accountable.", order: 8, status: "not_started", tips: ["Follow official ECI results.", "Engage in civic discourse.", "Plan for the next election cycle."], documents_needed: [] },
  ],
  election_worker: [
    { milestone_id: "training_enrollment", title: "Complete Training", description: "Enroll in official ECI training for polling officers.", order: 1, status: "not_started", tips: ["Contact your DEO for training schedule.", "Complete all mandatory modules."], documents_needed: ["Appointment Letter", "Government ID"] },
    { milestone_id: "booth_assignment", title: "Receive Booth Assignment", description: "Get your assigned polling station details.", order: 2, status: "not_started", tips: ["Check assignment on ECI portal.", "Visit the booth beforehand."], documents_needed: ["Official Assignment Letter"] },
    { milestone_id: "material_collection", title: "Collect Polling Materials", description: "Collect EVMs, VVPAT, and other materials.", order: 3, status: "not_started", tips: ["Verify all material counts.", "Test EVMs before polling day."], documents_needed: ["Material Receipt Form"] },
    { milestone_id: "booth_setup", title: "Set Up Polling Booth", description: "Prepare the booth as per ECI guidelines.", order: 4, status: "not_started", tips: ["Follow the booth layout manual.", "Ensure accessibility compliance."], documents_needed: ["Booth Layout Manual"] },
    { milestone_id: "polling_day_duties", title: "Execute Polling Day Duties", description: "Manage the polling process professionally.", order: 5, status: "not_started", tips: ["Arrive early.", "Follow all protocols strictly."], documents_needed: ["Duty Roster", "ID Badge"] },
    { milestone_id: "counting_process", title: "Counting & Reporting", description: "Participate in vote counting and result reporting.", order: 6, status: "not_started", tips: ["Maintain strict integrity.", "Follow chain-of-custody procedures."], documents_needed: ["Counting Hall Pass"] },
  ],
  overseas_voter: [
    { milestone_id: "eligibility_check", title: "Check Eligibility", description: "Verify your eligibility as an overseas/NRI voter.", order: 1, status: "not_started", tips: ["NRI voters must have a valid Indian passport.", "Check if your constituency allows postal ballots.", "Register on NVSP portal under NRI section."], documents_needed: ["Valid Indian Passport", "Visa/Residence Permit of current country"] },
    { milestone_id: "nri_registration", title: "Register as NRI Voter", description: "Complete Form 6A on the NVSP portal.", order: 2, status: "not_started", tips: ["Fill Form 6A online at nvsp.in.", "Attach passport copy and address proof.", "Track application status online."], documents_needed: ["Form 6A", "Passport Copy", "Address Proof Abroad"] },
    { milestone_id: "postal_ballot_request", title: "Request Postal Ballot", description: "Apply for a postal ballot if you cannot travel.", order: 3, status: "not_started", tips: ["Submit Form 12D electronically.", "Note the deadline for ballot requests.", "Track your ballot application."], documents_needed: ["Form 12D", "Passport Copy"] },
    { milestone_id: "ballot_completion", title: "Complete & Return Ballot", description: "Fill and return your postal ballot before the deadline.", order: 4, status: "not_started", tips: ["Follow all instructions carefully.", "Return via registered post.", "Ensure it reaches before counting day."], documents_needed: ["Postal Ballot", "Attestation Form"] },
    { milestone_id: "result_tracking", title: "Track Results", description: "Follow the election results from abroad.", order: 5, status: "not_started", tips: ["Use the ECI results portal.", "Follow official news sources."], documents_needed: [] },
  ],
};

const PERSONA_LABELS = {
  first_time_voter: "First-Time Voter",
  returning_voter: "Returning Voter",
  election_worker: "Election Worker",
  overseas_voter: "Overseas Voter",
};

export { PERSONA_LABELS };

export const createUserProfile = async (uid, data) => {
  const userRef = doc(db, "users", uid);
  await setDoc(userRef, {
    uid,
    createdAt: new Date(),
    updatedAt: new Date(),
    onboarding_complete: true,
    ...data
  }, { merge: true });

  // Create persona-specific milestones
  const persona = data.persona || "first_time_voter";
  const milestones = MILESTONE_TEMPLATES[persona] || MILESTONE_TEMPLATES.first_time_voter;

  const batch = writeBatch(db);
  for (const m of milestones) {
    const mRef = doc(db, `users/${uid}/milestones`, m.milestone_id);
    batch.set(mRef, {
      ...m,
      createdAt: new Date(),
    });
  }
  await batch.commit();
};

export const getUserProfile = async (uid) => {
  const userRef = doc(db, "users", uid);
  const snap = await getDoc(userRef);
  if (snap.exists()) {
    return snap.data();
  }
  return null;
};

export const subscribeToMilestones = (uid, callback) => {
  if (!uid) return () => {};
  const q = query(
    collection(db, `users/${uid}/milestones`),
    orderBy("order", "asc")
  );
  return onSnapshot(q, (snapshot) => {
    const milestones = snapshot.docs.map(d => ({ id: d.id, ...d.data() }));
    callback(milestones);
  });
};
