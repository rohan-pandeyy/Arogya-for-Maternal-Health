"use client"

import {
  Avatar,
  AvatarFallback,
  AvatarImage,
  AvatarBadge,
} from "@/components/ui/avatar"
import { Button } from "@/components/ui/button"
import { Settings, LogOut, LayoutDashboard, CircleUser } from "lucide-react"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

type AvatarDropdownProps = {
  email?: string
  imageSrc?: string
  onSignOut: () => void | Promise<void>
}

function getInitials(label: string) {
  return label
    .split(/[\s._-]+/)
    .filter(Boolean)
    .map((part) => part[0])
    .join("")
    .slice(0, 2)
    .toUpperCase()
}

export function AvatarDropdown({ email, imageSrc, onSignOut }: AvatarDropdownProps) {
  const displayLabel = email?.split("@")[0] ?? "User"
  const initials = getInitials(displayLabel) || "U"

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon" className="rounded-full">
          <Avatar>
            {imageSrc ? <AvatarImage src={imageSrc} alt={displayLabel} /> : null}
            <AvatarFallback>{initials}</AvatarFallback>
            <AvatarBadge className="bg-green-600 dark:bg-green-800" />
          </Avatar>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-56">
        <DropdownMenuLabel className="flex flex-col gap-0.5 px-1.5 py-1">
          <span className="text-sm font-medium text-foreground">{displayLabel}</span>
          {email ? (
            <span className="text-xs font-normal text-muted-foreground">{email}</span>
          ) : null}
        </DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuGroup>
          <DropdownMenuLabel>My Account</DropdownMenuLabel>
          <DropdownMenuItem><CircleUser />Profile</DropdownMenuItem>
          <DropdownMenuItem><LayoutDashboard />Dashboard</DropdownMenuItem>
          <DropdownMenuItem><Settings />Settings</DropdownMenuItem>
          <DropdownMenuSeparator />
          <DropdownMenuItem variant="destructive" onSelect={() => void onSignOut()}>
            <LogOut />Log out
          </DropdownMenuItem>
        </DropdownMenuGroup>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
