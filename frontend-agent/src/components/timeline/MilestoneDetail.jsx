import * as React from "react"
import { Card } from "../ui/Card"
import { Badge } from "../ui/Badge"
import { FileText, Lightbulb } from "lucide-react"

export function MilestoneDetail({ milestone }) {
  if (!milestone) return null;
  return (
    <Card className="p-6 bg-slate-50 border-none shadow-inner">
      <h3 className="text-lg font-bold text-slate-900">{milestone.title}</h3>
      <p className="mt-2 text-slate-600">{milestone.description}</p>
      
      {milestone.tips && milestone.tips.length > 0 && (
        <div className="mt-4">
          <div className="flex items-center gap-2 font-medium text-accent">
            <Lightbulb className="h-4 w-4" />
            <span>Tips</span>
          </div>
          <ul className="mt-2 space-y-1 text-sm text-slate-600 list-disc pl-5">
            {milestone.tips.map((tip, i) => <li key={i}>{tip}</li>)}
          </ul>
        </div>
      )}

      {milestone.documents_needed && milestone.documents_needed.length > 0 && (
        <div className="mt-4">
          <div className="flex items-center gap-2 font-medium text-primary">
            <FileText className="h-4 w-4" />
            <span>Documents Needed</span>
          </div>
          <div className="mt-2 flex flex-wrap gap-2">
            {milestone.documents_needed.map((doc, i) => (
              <Badge key={i} variant="outline" className="bg-white">{doc}</Badge>
            ))}
          </div>
        </div>
      )}
    </Card>
  )
}
