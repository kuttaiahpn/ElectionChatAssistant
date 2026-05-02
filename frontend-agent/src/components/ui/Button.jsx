import * as React from "react"
import { cn } from "../../utils/cn"

const Button = React.forwardRef(({ className, variant = "default", size = "default", ...props }, ref) => {
  return (
    <button
      ref={ref}
      className={cn(
        "inline-flex items-center justify-center rounded-2xl text-sm font-medium ring-offset-white transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50",
        {
          "bg-primary text-white hover:bg-primary/90": variant === "default",
          "bg-secondary text-white hover:bg-secondary/90": variant === "secondary",
          "border border-slate-200 bg-white hover:bg-slate-100 hover:text-slate-900": variant === "outline",
          "hover:bg-slate-100 hover:text-slate-900": variant === "ghost",
          "h-11 px-4 py-2": size === "default",
          "h-9 rounded-xl px-3": size === "sm",
          "h-14 rounded-2xl px-8": size === "lg",
          "h-11 w-11": size === "icon",
        },
        className
      )}
      {...props}
    />
  )
})
Button.displayName = "Button"

export { Button }
