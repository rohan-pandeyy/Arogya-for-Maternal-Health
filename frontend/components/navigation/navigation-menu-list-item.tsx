"use client"

import * as React from "react"
import Link from "next/link"

import { NavigationMenuLink } from "@/components/ui/navigation-menu"

type NavigationMenuListItemProps = React.ComponentPropsWithoutRef<"li"> & {
  href: string
  title: string
}

export function NavigationMenuListItem({
  title,
  children,
  href,
  ...props
}: NavigationMenuListItemProps) {
  return (
    <li {...props}>
      <NavigationMenuLink asChild>
        <Link href={href}>
          <div className="flex flex-col gap-1 text-sm">
            <div className="leading-none font-medium">{title}</div>
            <div className="line-clamp-2 text-muted-foreground">{children}</div>
          </div>
        </Link>
      </NavigationMenuLink>
    </li>
  )
}