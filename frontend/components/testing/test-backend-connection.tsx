"use client"

import { useState } from "react"

import { apiFetch } from "@/infrastructure/auth-api/client"
import { Button } from "@/components/ui/button"

export function TestBackendConnection() {
  const [status, setStatus] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)

  const handleClick = async () => {
    setIsLoading(true)
    setStatus(null)

    try {
      const response = await apiFetch("/health")

      if (!response.ok) {
        const message = await response.text()
        setStatus(`Error: ${response.status} ${message}`)
        return
      }

      const data = (await response.json()) as { status?: string; timestamp?: string }
      setStatus(`Success: ${data.status ?? "ok"} at ${data.timestamp ?? "unknown"}`)
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unknown error"
      setStatus(`Error: ${message}`)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <section className="rounded-lg border border-border/60 p-4">
      <div className="flex flex-col gap-3">
        <Button onClick={handleClick} disabled={isLoading}>
          {isLoading ? "Testing..." : "Test Backend Connection"}
        </Button>
        <p className="text-sm text-muted-foreground">
          {status ?? "Click the button to test the FastAPI connection."}
        </p>
      </div>
    </section>
  )
}
