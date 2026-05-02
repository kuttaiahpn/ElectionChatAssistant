import * as React from "react"
import { motion } from "framer-motion"
import { Card } from "../ui/Card"
import { cn } from "../../utils/cn"

export function PersonaCard({ title, description, icon: Icon, selected, onClick, index }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1, duration: 0.3 }}
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
    >
      <Card
        className={cn(
          "relative flex cursor-pointer flex-col gap-4 p-6 transition-all",
          selected ? "border-primary ring-1 ring-primary bg-primary/5" : "hover:border-slate-300 hover:bg-slate-50"
        )}
        onClick={onClick}
      >
        <div className={cn("inline-flex h-12 w-12 items-center justify-center rounded-xl", selected ? "bg-primary text-white" : "bg-slate-100 text-slate-700")}>
          <Icon className="h-6 w-6" />
        </div>
        <div>
          <h3 className="font-semibold text-slate-900">{title}</h3>
          <p className="mt-1 text-sm text-slate-500">{description}</p>
        </div>
      </Card>
    </motion.div>
  )
}
