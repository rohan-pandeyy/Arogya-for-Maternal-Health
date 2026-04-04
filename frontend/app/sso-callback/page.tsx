"use client"

import { useEffect } from "react"
import Link from "next/link"
import { useRouter, useSearchParams } from "next/navigation"

const REDIRECT_DELAY_MS = 2500

export default function SsoCallbackPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const status = searchParams.get("status")

  useEffect(() => {
    const timeout = window.setTimeout(() => {
      router.push("/panel")
      router.refresh()
    }, REDIRECT_DELAY_MS)

    return () => window.clearTimeout(timeout)
  }, [router])

  const isSuccess = status === "success"

  return (
    <main className="mx-auto flex min-h-[calc(100svh-57px)] w-full max-w-lg flex-col items-center justify-center gap-4 px-4 py-10 text-center">
      <h1 className="text-2xl font-semibold">
        {isSuccess ? "Google Calendar connected" : "Google Calendar connection failed"}
      </h1>
      <p className="text-muted-foreground">
        {isSuccess
          ? "You can now create reminders from chat. Redirecting you back..."
          : "Please try connecting again. Redirecting you back..."}
      </p>
      <Link href="/panel" className="text-sm underline-offset-4 hover:underline">
        Go to panel now
      </Link>
    </main>
  )
}
