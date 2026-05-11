import * as React from "react"
import { useNavigate } from "react-router-dom"
import { ArrowLeft, Send } from "lucide-react"
import { Button } from "../components/ui/Button"
import { ChatBubble } from "../components/chat/ChatBubble"
import { TypingIndicator } from "../components/chat/TypingIndicator"
import { QuickActions } from "../components/chat/QuickActions"
import { sendMessageToAgent } from "../services/chatService"
import { useAuth } from "../hooks/useAuth"

const SUGGESTED_ACTIONS = [
  "What documents do I need?",
  "Am I registered?",
  "When is the next deadline?"
];

export default function Chat() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [messages, setMessages] = React.useState([
    { id: "1", role: "assistant", content: "Hi! I'm your Election Assistant. How can I help you prepare today?" }
  ]);
  const [input, setInput] = React.useState("");
  const [isTyping, setIsTyping] = React.useState(false);
  const scrollRef = React.useRef(null);

  const scrollToBottom = () => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  };

  React.useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const handleSend = async (text) => {
    if (!text.trim() || !user) return;
    
    const userMsg = { id: Date.now().toString(), role: "user", content: text };
    setMessages(prev => [...prev, userMsg]);
    setInput("");
    setIsTyping(true);

    try {
      // Maintain history for context
      const history = messages.map(m => ({ role: m.role, content: m.content }));
      const sessionId = user.uid + "_session"; 
      const response = await sendMessageToAgent(text, sessionId, user.uid, history);
      
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        role: "assistant",
        content: response.content,
        metadata: response.metadata
      }]);
    } catch (error) {
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        role: "assistant",
        content: "Sorry, I'm having trouble connecting right now. Please try again."
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-white">
      <header className="flex-none h-14 border-b border-slate-200 flex items-center px-4 bg-white z-10 shadow-sm">
        <Button variant="ghost" size="icon" onClick={() => navigate("/dashboard")} aria-label="Go back">
          <ArrowLeft className="h-5 w-5" />
        </Button>
        <div className="ml-3 font-semibold text-slate-900">Election Assistant</div>
      </header>

      <div className="flex-1 overflow-y-auto p-4 bg-slate-50/50" ref={scrollRef}>
        <div className="max-w-3xl mx-auto flex flex-col pb-4">
          {messages.map((m) => (
            <ChatBubble key={m.id} message={m} />
          ))}
          {isTyping && <TypingIndicator />}
        </div>
      </div>

      <div className="flex-none bg-white border-t border-slate-200 p-4 pb-safe">
        <div className="max-w-3xl mx-auto flex flex-col gap-3">
          <QuickActions actions={SUGGESTED_ACTIONS} onSelect={handleSend} />
          <div className="relative flex items-center bg-slate-100 rounded-3xl p-1 pr-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend(input)}
              placeholder="Ask anything..."
              className="flex-1 bg-transparent border-none focus:ring-0 px-4 py-3 outline-none text-slate-900"
              disabled={isTyping}
            />
            <Button 
              size="icon" 
              className="rounded-full shrink-0 h-10 w-10 bg-primary hover:bg-primary/90 text-white"
              onClick={() => handleSend(input)}
              disabled={isTyping || !input.trim()}
              aria-label="Send message"
            >
              <Send className="h-4 w-4 ml-0.5" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}
