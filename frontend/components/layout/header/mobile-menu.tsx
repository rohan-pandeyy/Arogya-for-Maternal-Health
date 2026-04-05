"use client"

import Link from "next/link"
import { MenuIcon } from "lucide-react"

import { AppHeaderThemeToggle } from "@/components/layout/header/theme-toggle-action"
import { AppHeaderUserMenu } from "@/components/layout/header/user-menu"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import { Separator } from "@/components/ui/separator"

const navigationSections = [
  {
    title: "Getting Started",
    links: [
      {
        href: "/",
        label: "Home",
        description: "Overview of the maternal health platform.",
      },
      {
        href: "/auth?mode=signin",
        label: "Sign In",
        description: "Continue securely with your account.",
      },
      {
        href: "/auth?mode=signup",
        label: "Sign Up",
        description: "Create a new account for care coordination.",
      },
    ],
  },
  {
    title: "Platform",
    links: [
      {
        href: "/panel",
        label: "Panel",
        description: "Open the doctor and patient workspace.",
      },
      {
        href: "/testimonies",
        label: "Testimonials",
        description: "Read experiences from mothers using Arogya.",
      },
    ],
  },
]

function MobileMenuLink({
  href,
  label,
  description,
}: {
  href: string
  label: string
  description: string
}) {
  return (
    <DialogClose asChild>
      <Link
        className="flex flex-col gap-1 rounded-lg border border-border px-3 py-3 text-left transition-colors hover:bg-muted"
        href={href}
      >
        <span className="text-sm font-medium text-foreground">{label}</span>
        <span className="text-sm text-muted-foreground">{description}</span>
      </Link>
    </DialogClose>
  )
}

export function AppHeaderMobileMenu() {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button aria-label="Open navigation menu" className="rounded-md" size="icon" variant="outline">
          <MenuIcon aria-hidden="true" />
          <span className="sr-only">Open navigation menu</span>
        </Button>
      </DialogTrigger>
      <DialogContent className="left-0 top-0 h-dvh max-w-none translate-x-0 translate-y-0 rounded-none border-0 bg-background p-4 shadow-none sm:p-6">
        <DialogHeader className="sr-only">
          <DialogTitle>Site navigation</DialogTitle>
          <DialogDescription>
            Access site navigation, theme controls, and account actions.
          </DialogDescription>
        </DialogHeader>

        <div className="flex h-full flex-col gap-6 overflow-y-auto pt-10">
          <div className="flex items-center gap-2">
            <AppHeaderThemeToggle />
            <AppHeaderUserMenu />
          </div>

          <Separator />

          <nav className="flex flex-col gap-6">
            {navigationSections.map((section) => (
              <section key={section.title} className="flex flex-col gap-3">
                <h2 className="text-xs font-semibold uppercase tracking-[0.2em] text-muted-foreground">
                  {section.title}
                </h2>
                <div className="flex flex-col gap-2">
                  {section.links.map((link) => (
                    <MobileMenuLink
                      key={link.href}
                      href={link.href}
                      label={link.label}
                      description={link.description}
                    />
                  ))}
                </div>
              </section>
            ))}
          </nav>
        </div>
      </DialogContent>
    </Dialog>
  )
}