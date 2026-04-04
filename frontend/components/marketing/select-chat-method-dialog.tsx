"use client"

import * as React from "react"
import { ArrowRight, Check } from "lucide-react"

import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Separator } from "@/components/ui/separator"
import { cn } from "@/lib/utils"

type SelectChatMethodDialogProps = {
  children: React.ReactNode
}

type ChatMethod = {
  label: string
  iconSrc: string
  iconAlt: string
}

const chatMethods: ChatMethod[] = [
  {
    label: "Whatsapp",
    iconSrc: "https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg",
    iconAlt: "WhatsApp logo",
  },
  {
    label: "Telegram",
    iconSrc: "https://upload.wikimedia.org/wikipedia/commons/8/82/Telegram_logo.svg",
    iconAlt: "Telegram logo",
  },
  {
    label: "iMessage",
    iconSrc: "https://upload.wikimedia.org/wikipedia/commons/5/51/IMessage_logo.svg",
    iconAlt: "iMessage logo",
  },
  {
    label: "Messenger",
    iconSrc: "https://upload.wikimedia.org/wikipedia/commons/6/63/Facebook_Messenger_logo_2025.svg",
    iconAlt: "Messenger logo",
  },
]

type ChatMethodRowProps = ChatMethod & {
  onSelect?: (label: string) => void
  disabled?: boolean
  selected?: boolean
}

type ChatMethodLogoProps = Pick<ChatMethod, "iconSrc" | "iconAlt"> & {
  selected?: boolean
}

function ChatMethodLogo({ iconSrc, iconAlt, selected }: ChatMethodLogoProps) {
  return (
    <span
      className={cn(
        "flex size-10 shrink-0 items-center justify-center overflow-hidden rounded-full p-2 ring-1 ring-border",
        selected && "ring-2 ring-primary/25"
      )}
    >
      <img
        alt={iconAlt}
        className="size-full object-contain"
        decoding="async"
        loading="lazy"
        src={iconSrc}
      />
    </span>
  )
}

function ChatMethodRow({
  label,
  iconSrc,
  iconAlt,
  onSelect,
  disabled,
  selected,
}: ChatMethodRowProps) {
  return (
    <Button
      type="button"
      variant="ghost"
      disabled={disabled}
      className={cn(
        "h-auto w-full justify-between rounded-md px-3 py-3 font-normal transition-colors",
        selected && "border border-primary/20 bg-primary/10 shadow-none hover:bg-primary/15"
      )}
      onClick={() => onSelect?.(label)}
    >
      <span className="flex items-center gap-3">
        <ChatMethodLogo iconAlt={iconAlt} iconSrc={iconSrc} selected={selected} />
        <span className={cn("text-sm text-foreground", selected && "font-medium")}>
          {label}
        </span>
      </span>
      {selected ? (
        <Check data-icon="inline-end" className="text-primary" />
      ) : (
        <ArrowRight data-icon="inline-end" className="opacity-40" />
      )}
    </Button>
  )
}

export function SelectChatMethodDialog({ children }: SelectChatMethodDialogProps) {
  const [selectedMethod, setSelectedMethod] = React.useState<string | null>(null)
  const [isLaunching, setIsLaunching] = React.useState(false)

  function handleSelectMethod(label: string) {
    setSelectedMethod((current) => (current === label ? null : label))
  }

  async function handleLaunchSelectedMethod() {
    if (selectedMethod !== "Telegram") {
      return
    }

    const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL
    if (!apiBaseUrl) {
      window.alert("Telegram link is not configured yet.")
      return
    }

    setIsLaunching(true)
    try {
      const normalizedBase = apiBaseUrl.replace(/\/$/, "")
      const botLinkPath = normalizedBase.endsWith("/api/v1")
        ? `${normalizedBase}/integrations/telegram/bot-link`
        : `${normalizedBase}/api/v1/integrations/telegram/bot-link`

      const response = await fetch(botLinkPath, { cache: "no-store" })

      if (!response.ok) {
        throw new Error("Unable to load Telegram bot link")
      }

      const payload = (await response.json()) as { url?: string }
      if (!payload.url) {
        throw new Error("Telegram bot link is missing")
      }

      window.open(payload.url, "_blank", "noopener,noreferrer")
    } catch {
      window.alert("Unable to open Telegram right now. Please try again.")
    } finally {
      setIsLaunching(false)
    }
  }

  return (
    <Dialog>
      <DialogTrigger asChild>{children}</DialogTrigger>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Select chat method</DialogTitle>
          <DialogDescription className="sr-only">
            Choose which chat app you want to use to continue.
          </DialogDescription>
        </DialogHeader>

        <div className="flex flex-col gap-4">
          <Input aria-label="Search app" placeholder="Search app" />
          <Separator />
          <div className="flex flex-col gap-1">
            {chatMethods.map((method) => (
              <ChatMethodRow
                key={method.label}
                {...method}
                selected={selectedMethod === method.label}
                onSelect={handleSelectMethod}
              />
            ))}
          </div>
        </div>

        <DialogFooter>
          <DialogClose asChild>
            <Button variant="outline">Cancel</Button>
          </DialogClose>
          <Button
            type="button"
            disabled={selectedMethod !== "Telegram" || isLaunching}
            onClick={handleLaunchSelectedMethod}
          >
            Select Chat Method
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}