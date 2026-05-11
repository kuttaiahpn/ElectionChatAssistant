import * as React from "react"
import { useNavigate } from "react-router-dom"
import { MessageSquare } from "lucide-react"
import { Header } from "../components/layout/Header"
import { Container } from "../components/layout/Container"
import { TimelineStepper } from "../components/timeline/TimelineStepper"
import { MilestoneDetail } from "../components/timeline/MilestoneDetail"
import { Button } from "../components/ui/Button"
import { useAuth } from "../hooks/useAuth"
import { useMilestones } from "../hooks/useFirestore"
import { getUserProfile, PERSONA_LABELS } from "../services/firestoreService"

export default function Dashboard() {
  const navigate = useNavigate();
  const { user, loading: authLoading } = useAuth();
  const { milestones, loading: milestonesLoading } = useMilestones(user?.uid);
  const [activeId, setActiveId] = React.useState(null);
  const [personaLabel, setPersonaLabel] = React.useState("Voter");

  React.useEffect(() => {
    if (!authLoading && !user) navigate("/");
  }, [user, authLoading, navigate]);

  // Fetch persona from Firestore profile
  React.useEffect(() => {
    if (!user?.uid) return;
    getUserProfile(user.uid).then((profile) => {
      if (profile?.persona) {
        setPersonaLabel(PERSONA_LABELS[profile.persona] || profile.persona);
      }
    });
  }, [user?.uid]);

  React.useEffect(() => {
    if (milestones.length > 0 && !activeId) {
      const inProgress = milestones.find(m => m.status === 'in_progress');
      setActiveId(inProgress ? inProgress.id : milestones[0].id);
    }
  }, [milestones, activeId]);

  if (authLoading || milestonesLoading) return <div className="p-8 text-center text-slate-500">Loading your journey...</div>;

  const completedCount = milestones.filter(m => m.status === 'completed').length;
  const progress = milestones.length > 0 ? Math.round((completedCount / milestones.length) * 100) : 0;
  
  const activeMilestone = milestones.find(m => m.id === activeId);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Header persona={personaLabel} progress={progress} />
      
      <Container className="flex-1 py-8 flex flex-col md:flex-row gap-8">
        <div className="md:w-1/3 w-full bg-white rounded-3xl p-6 shadow-sm border border-slate-100 h-fit">
          <h2 className="text-xl font-bold text-slate-900 mb-6">Your Journey</h2>
          {milestones.length > 0 ? (
            <TimelineStepper 
              milestones={milestones} 
              activeId={activeId} 
              onSelect={setActiveId} 
            />
          ) : (
            <div className="text-sm text-slate-500 italic">No milestones available. Chat with the agent to generate your timeline!</div>
          )}
        </div>
        
        <div className="md:w-2/3 w-full">
          <MilestoneDetail milestone={activeMilestone} />
        </div>
      </Container>

      <div className="fixed bottom-6 right-6 z-50">
        <Button 
          size="lg" 
          className="rounded-full h-14 shadow-lg shadow-primary/30 gap-2 pl-6 pr-8 text-base"
          onClick={() => navigate("/chat")}
        >
          <MessageSquare className="h-5 w-5" />
          Ask Assistant
        </Button>
      </div>
    </div>
  )
}
