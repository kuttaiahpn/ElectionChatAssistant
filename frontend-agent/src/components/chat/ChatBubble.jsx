import * as React from "react"
import { cn } from "../../utils/cn"
import ReactMarkdown from "react-markdown"

export function ChatBubble({ message }) {
  const isUser = message.role === "user";
  
  return (
    <div className={cn("flex w-full mb-4", isUser ? "justify-end" : "justify-start")}>
      <div 
        className={cn(
          "max-w-[85%] rounded-2xl px-4 py-3 text-sm shadow-sm",
          isUser ? "bg-primary text-white rounded-br-none" : "bg-white border border-slate-200 text-slate-800 rounded-bl-none"
        )}
      >
        <div className="prose prose-sm max-w-none dark:prose-invert">
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </div>
        {message.metadata?.milestone_updated && (
          <div className="mt-2 text-xs font-semibold bg-secondary/10 text-secondary p-2 rounded-lg flex items-center gap-1">
            <span>✅ Updated: {message.metadata.milestone_updated}</span>
          </div>
        )}
      </div>
    </div>
  )
}
