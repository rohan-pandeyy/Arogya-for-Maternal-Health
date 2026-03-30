"use client"

import Link from "next/link"
import { useRouter } from "next/navigation"

import { AvatarDropdown } from "@/components/navigation/avatar"
import { authClient } from "@/lib/auth-client"
import { ThemeToggle } from "@/components/theme-toggle"
import { SiteNavigationMenu } from "@/components/navigation/site-navigation-menu"
import { Button } from "@/components/ui/button"

const navButtonClass =
  "inline-flex items-center rounded-md border border-border bg-background px-3 py-1.5 text-sm text-foreground transition-colors hover:bg-muted"

export function AppHeader() {
  const router = useRouter()
  const { data: session } = authClient.useSession()

  const handleSignOut = async () => {
    await authClient.signOut({
      fetchOptions: {
        onSuccess: () => {
          router.push("/auth?mode=signin")
        },
      },
    })
  }

  return (
    <header className="sticky top-0 z-50 border-b bg-background px-4 py-3 md:px-6">
      <div className="mx-auto flex w-full max-w-6xl items-center justify-between gap-3 rounded-xl border border-border bg-background px-3 py-2 shadow-sm">
        <div className="flex min-w-0 flex-1 items-center gap-3">
          <Link
            aria-label="Arogya for Maternal Health"
            className="flex shrink-0 items-center gap-2"
            href="/"
          >
            <img
              alt=""
              aria-hidden="true"
              className="h-8 w-auto shrink-0 transform translate-y-1"
              src="/ArogyaBrandName.svg"
            />
            <span className="font-[satisfy] text-lg leading-none italic">
              for
            </span>
            <span className="text-lg font-medium leading-none text-foreground">
              Maternal Health
            </span>
          </Link>
          <SiteNavigationMenu className="min-w-0 flex-1" />
        </div>

        <div className="flex shrink-0 items-center gap-2">
          <ThemeToggle />
          {!session ? (
            <Link className={navButtonClass} href="/auth?mode=signin">
              Sign In
            </Link>
          ) : (
            <AvatarDropdown
              email={session.user.email ?? undefined}
              onSignOut={handleSignOut}
            />
          )}
        </div>
      </div>
    </header>
  )
}