import * as React from "react"
import { useNavigate } from "react-router-dom"
import { Users, RotateCcw, Badge as BadgeIcon, Plane } from "lucide-react"
import { Container } from "../components/layout/Container"
import { PersonaCard } from "../components/persona/PersonaCard"
import { Button } from "../components/ui/Button"
import { loginAnonymously } from "../services/authService"
import { createUserProfile } from "../services/firestoreService"

const PERSONAS = [
  { id: "first_time_voter", title: "First-Time Voter", description: "I'm voting for the first time", icon: Users },
  { id: "returning_voter", title: "Returning Voter", description: "I've voted before", icon: RotateCcw },
  { id: "election_worker", title: "Election Worker", description: "I'm a polling official", icon: BadgeIcon },
  { id: "overseas_voter", title: "Overseas Voter", description: "I'm voting from abroad", icon: Plane },
]

export default function Onboarding() {
  const navigate = useNavigate();
  const [selectedPersona, setSelectedPersona] = React.useState(null);
  const [state, setState] = React.useState("KA");
  const [loading, setLoading] = React.useState(false);

  const handleGetStarted = async () => {
    if (!selectedPersona) return;
    setLoading(true);
    try {
      const user = await loginAnonymously();
      await createUserProfile(user.uid, {
        persona: selectedPersona,
        state: state
      });
      navigate("/dashboard");
    } catch (error) {
      console.error(error);
      setLoading(false);
    }
  };

  return (
    <Container className="min-h-screen flex flex-col items-center justify-center py-12">
      <div className="text-center max-w-2xl mx-auto mb-12">
        <h1 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
          Welcome to your Election Assistant
        </h1>
        <p className="mt-4 text-lg text-slate-600">
          To give you the most accurate information, please tell us a bit about yourself.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 w-full max-w-3xl mx-auto">
        {PERSONAS.map((p, index) => (
          <PersonaCard
            key={p.id}
            index={index}
            title={p.title}
            description={p.description}
            icon={p.icon}
            selected={selectedPersona === p.id}
            onClick={() => setSelectedPersona(p.id)}
          />
        ))}
      </div>

      {selectedPersona && (
        <div className="mt-12 w-full max-w-xs flex flex-col gap-4 animate-in fade-in slide-in-from-bottom-4">
          <select 
            value={state}
            onChange={(e) => setState(e.target.value)}
            className="h-11 w-full rounded-2xl border border-slate-200 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
            aria-label="Select your state"
          >
            <option value="KA">Karnataka</option>
            <option value="MH">Maharashtra</option>
            <option value="DL">Delhi</option>
          </select>
          <Button 
            size="lg" 
            className="w-full text-base" 
            onClick={handleGetStarted}
            disabled={loading}
          >
            {loading ? "Preparing your journey..." : "Get Started"}
          </Button>
        </div>
      )}
    </Container>
  )
}
