import * as React from "react"
import { Badge } from "../ui/Badge"
import { cn } from "../../utils/cn"

export function Header({ persona = "Voter", progress = 0, className }) {
  return (
    <header className={cn("sticky top-0 z-50 w-full border-b border-slate-200 bg-white/80 backdrop-blur", className)}>
      <div className="flex h-14 items-center justify-between px-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-2">
          <span className="font-semibold text-slate-900">Election Assistant</span>
          <Badge variant="outline" className="ml-2 hidden sm:inline-flex">{persona}</Badge>
        </div>
        <div className="flex items-center gap-3">
          <div className="hidden sm:block text-sm text-slate-500 font-medium">Progress</div>
          <div className="h-2 w-24 sm:w-32 rounded-full bg-slate-100 overflow-hidden">
            <div 
              className="h-full bg-primary transition-all duration-500 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
          <span className="text-sm font-semibold text-slate-700">{progress}%</span>
        </div>
      </div>
    </header>
  )
}
