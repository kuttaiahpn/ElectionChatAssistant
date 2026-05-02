import * as React from "react"
import { Badge } from "../ui/Badge"

export function QuickActions({ actions, onSelect }) {
  if (!actions || actions.length === 0) return null;
  return (
    <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide px-4">
      {actions.map((action, i) => (
        <Badge 
          key={i} 
          variant="outline" 
          className="whitespace-nowrap cursor-pointer hover:bg-slate-200 transition-colors bg-white px-3 py-1.5"
          onClick={() => onSelect(action)}
        >
          {action}
        </Badge>
      ))}
    </div>
  )
}
