"use client"

import * as React from "react"
import Link from "next/link"

import { NavigationMenuListItem } from "@/components/navigation/navigation-menu-list-item"
import {
  NavigationMenu,
  NavigationMenuContent,
  NavigationMenuItem,
  NavigationMenuLink,
  NavigationMenuList,
  NavigationMenuTrigger,
  navigationMenuTriggerStyle,
} from "@/components/ui/navigation-menu"
import { cn } from "@/lib/utils"

const platformLinks: { title: string; href: string; description: string }[] = [
  {
    title: "Doctor Panel",
    href: "/panel",
    description: "Access checkups, patient risk insights, and care planning from one place.",
  },
  {
    title: "Patient Access",
    href: "/auth?mode=signin",
    description: "Single sign-in entry for patients, doctors, and support staff.",
  },
  {
    title: "Pregnancy Profiles",
    href: "/panel",
    description: "Track pregnancy stages and monitor profile changes safely over time.",
  },
  {
    title: "Risk Monitoring",
    href: "/panel",
    description: "Surface high-priority maternal health risks for faster intervention.",
  },
]

type SiteNavigationMenuProps = {
  className?: string
}

export function SiteNavigationMenu({ className }: SiteNavigationMenuProps) {
  return (
    <NavigationMenu className={cn("max-w-none justify-start", className)}>
      <NavigationMenuList className="flex-nowrap justify-start gap-1 overflow-x-auto">
        <NavigationMenuItem>
          <NavigationMenuTrigger>Getting Started</NavigationMenuTrigger>
          <NavigationMenuContent>
            <ul className="grid w-[320px] gap-2">
              <NavigationMenuListItem href="/" title="Introduction">
                Overview of the maternal health platform and the primary workflow.
              </NavigationMenuListItem>
              <NavigationMenuListItem href="/auth?mode=signin" title="Sign In">
                Continue securely with a unified sign-in experience.
              </NavigationMenuListItem>
              <NavigationMenuListItem href="/auth?mode=signup" title="Sign Up">
                Create a new account for maternal care coordination.
              </NavigationMenuListItem>
            </ul>
          </NavigationMenuContent>
        </NavigationMenuItem>

        <NavigationMenuItem className="hidden md:flex">
          <NavigationMenuTrigger>Platform</NavigationMenuTrigger>
          <NavigationMenuContent>
            <ul className="grid w-[400px] gap-2 md:w-[500px] md:grid-cols-2">
              {platformLinks.map((link) => (
                <NavigationMenuListItem key={link.title} href={link.href} title={link.title}>
                  {link.description}
                </NavigationMenuListItem>
              ))}
            </ul>
          </NavigationMenuContent>
        </NavigationMenuItem>

        <NavigationMenuItem>
          <NavigationMenuLink asChild className={navigationMenuTriggerStyle()}>
            <Link href="/panel">Panel</Link>
          </NavigationMenuLink>
        </NavigationMenuItem>
      </NavigationMenuList>
    </NavigationMenu>
  )
}