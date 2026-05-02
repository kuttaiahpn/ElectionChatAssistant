import * as React from "react"
import { Check, CircleDot, Circle } from "lucide-react"
import { cn } from "../../utils/cn"

export function TimelineStepper({ milestones, activeId, onSelect }) {
  return (
    <div className="relative border-l-2 border-slate-200 ml-4 py-4 space-y-8">
      {milestones.map((m, idx) => {
        const isCompleted = m.status === 'completed';
        const isInProgress = m.status === 'in_progress';
        const isActive = m.id === activeId;
        
        return (
          <div key={m.id} className="relative pl-8">
            <button 
              className={cn(
                "absolute -left-[11px] flex h-5 w-5 items-center justify-center rounded-full bg-white ring-2 ring-white transition-all",
                isCompleted ? "text-secondary" : isInProgress ? "text-primary" : "text-slate-300"
              )}
              onClick={() => onSelect(m.id)}
            >
              {isCompleted ? <Check className="h-4 w-4 bg-secondary text-white rounded-full p-0.5" /> : 
               isInProgress ? <CircleDot className="h-5 w-5 animate-pulse" /> : 
               <Circle className="h-4 w-4" />}
            </button>
            <div 
              className={cn(
                "cursor-pointer transition-colors", 
                isActive ? "text-slate-900" : "text-slate-600 hover:text-slate-900"
              )}
              onClick={() => onSelect(m.id)}
            >
              <h4 className={cn("font-semibold", isActive && "text-primary")}>{m.title}</h4>
              <p className="text-sm mt-1">{m.description}</p>
            </div>
          </div>
        )
      })}
    </div>
  )
}
