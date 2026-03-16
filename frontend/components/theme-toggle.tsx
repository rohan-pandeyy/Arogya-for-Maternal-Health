"use client"

import * as React from "react"
import { Moon, SunMedium } from "lucide-react"
import { useTheme } from "next-themes"

import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

type ThemeToggleProps = {
  className?: string
}

export function ThemeToggle({ className }: ThemeToggleProps) {
  const { resolvedTheme, setTheme } = useTheme()
  const [mounted, setMounted] = React.useState(false)

  React.useEffect(() => {
    setMounted(true)
  }, [])

  const isDarkTheme = mounted && resolvedTheme === "dark"

  return (
    <Button
      aria-label={isDarkTheme ? "Switch to light theme" : "Switch to dark theme"}
      className={cn("shrink-0 rounded-md", !mounted && "invisible", className)}
      size="icon"
      variant="outline"
      onClick={() => setTheme(isDarkTheme ? "light" : "dark")}
      type="button"
    >
      {isDarkTheme ? <SunMedium aria-hidden="true" /> : <Moon aria-hidden="true" />}
    </Button>
  )
}