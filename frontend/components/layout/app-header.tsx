"use client"

import { AppHeaderBrand } from "@/components/layout/header/brand"
import { AppHeaderNavigation } from "@/components/layout/header/navigation"
import { AppHeaderThemeToggle } from "@/components/layout/header/theme-toggle-action"
import { AppHeaderUserMenu } from "@/components/layout/header/user-menu"

export function AppHeader() {
  return (
    <header className="sticky top-0 z-50 border-b bg-background px-4 py-3 md:px-6">
      <div className="mx-auto flex w-full max-w-6xl items-center justify-between gap-3 rounded-xl border border-border bg-background px-3 py-2 shadow-sm">
        <div className="flex min-w-0 flex-1 items-center gap-3">
          <AppHeaderBrand />
          <AppHeaderNavigation />
        </div>

        <div className="flex shrink-0 items-center gap-2">
          <AppHeaderThemeToggle />
          <AppHeaderUserMenu />
        </div>
      </div>
    </header>
  )
}