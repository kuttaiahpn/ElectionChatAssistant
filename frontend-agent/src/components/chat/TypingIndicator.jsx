import * as React from "react"

export function TypingIndicator() {
  return (
    <div className="flex w-full mb-4 justify-start">
      <div className="bg-slate-100 rounded-2xl rounded-bl-none px-4 py-3 flex items-center gap-1">
        <div className="h-2 w-2 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
        <div className="h-2 w-2 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
        <div className="h-2 w-2 bg-slate-400 rounded-full animate-bounce"></div>
      </div>
    </div>
  )
}
