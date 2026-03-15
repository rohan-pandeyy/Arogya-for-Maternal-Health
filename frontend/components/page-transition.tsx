"use client"

import * as React from "react"
import { usePathname, useSearchParams } from "next/navigation"

type PageTransitionProps = {
  children: React.ReactNode
}

export function PageTransition({ children }: PageTransitionProps) {
  const pathname = usePathname()
  const searchParams = useSearchParams()
  const routeKey = `${pathname}?${searchParams.toString()}`

  return (
    <div key={routeKey} className="animate-[heroFadeUp_700ms_ease-out_both]">
      {children}
    </div>
  )
}