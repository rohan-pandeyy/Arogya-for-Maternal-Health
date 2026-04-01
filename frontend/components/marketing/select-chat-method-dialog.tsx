"use client"

import * as React from "react"
import {
  ArrowRight,
  MessageCircle,
  MessageSquareText,
  MessagesSquare,
  Send,
} from "lucide-react"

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

type SelectChatMethodDialogProps = {
  children: React.ReactNode
}

type ChatMethod = {
  label: string
  icon: React.ReactNode
}

const chatMethods: ChatMethod[] = [
  {
    label: "Whatsapp",
    icon: <MessageCircle data-icon="inline-start" />,
  },
  {
    label: "Telegram",
    icon: <Send data-icon="inline-start" />,
  },
  {
    label: "iMessage",
    icon: <MessageSquareText data-icon="inline-start" />,
  },
  {
    label: "Messenger",
    icon: <MessagesSquare data-icon="inline-start" />,
  },
]

type ChatMethodRowProps = ChatMethod & {
  onSelect?: (label: string) => void
  disabled?: boolean
}

function ChatMethodRow({ label, icon, onSelect, disabled }: ChatMethodRowProps) {
  return (
    <Button
      type="button"
      variant="ghost"
      disabled={disabled}
      className="h-auto w-full justify-between rounded-md px-3 py-3 font-normal"
      onClick={() => onSelect?.(label)}
    >
      <span className="flex items-center gap-3">
        <span className="text-muted-foreground">{icon}</span>
        <span className="text-sm text-foreground">{label}</span>
      </span>
      <ArrowRight data-icon="inline-end" />
    </Button>
  )
}

export function SelectChatMethodDialog({ children }: SelectChatMethodDialogProps) {
  const [isOpeningTelegram, setIsOpeningTelegram] = React.useState(false)

  async function handleSelectMethod(label: string) {
    if (label !== "Telegram") {
      return
    }

    const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL
    if (!apiBaseUrl) {
      window.alert("Telegram link is not configured yet.")
      return
    }

    setIsOpeningTelegram(true)
    try {
      const normalizedBase = apiBaseUrl.replace(/\/$/, "")
      const botLinkPath = normalizedBase.endsWith("/api/v1")
        ? `${normalizedBase}/integrations/telegram/bot-link`
        : `${normalizedBase}/api/v1/integrations/telegram/bot-link`

      const response = await fetch(
        botLinkPath,
        { cache: "no-store" }
      )

      if (!response.ok) {
        throw new Error("Unable to load Telegram bot link")
      }

      const payload = (await response.json()) as { url?: string }
      if (!payload.url) {
        throw new Error("Telegram bot link is missing")
      }

      window.location.assign(payload.url)
    } catch {
      window.alert("Unable to open Telegram right now. Please try again.")
    } finally {
      setIsOpeningTelegram(false)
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
                disabled={isOpeningTelegram && method.label === "Telegram"}
                onSelect={handleSelectMethod}
              />
            ))}
          </div>
        </div>

        <DialogFooter>
          <DialogClose asChild>
            <Button variant="outline">Cancel</Button>
          </DialogClose>
          <DialogClose asChild>
            <Button type="button">Save changes</Button>
          </DialogClose>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}