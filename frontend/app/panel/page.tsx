import { redirect } from "next/navigation"

import { getServerAuthToken, getServerSession } from "@/infrastructure/auth-api/server"
import { TestBackendConnection } from "@/components/testing/test-backend-connection"

function getRoleFromEmail(email: string): "doctor" | "patient" {
  const doctorEmailSignals = ["doctor", "dr.", "@hospital.", "@clinic.", "@med."]
  const lowered = email.toLowerCase()
  return doctorEmailSignals.some((signal) => lowered.includes(signal)) ? "doctor" : "patient"
}

export default async function PanelPage() {
  const session = await getServerSession()

  if (!session) {
    redirect("/auth?mode=signin")
  }

  const primaryEmail = session.user.email
  const authToken = await getServerAuthToken()

  const role = getRoleFromEmail(primaryEmail ?? "")

  return (
    <main className="mx-auto flex min-h-[calc(100svh-57px)] w-full max-w-4xl flex-col gap-4 px-4 py-8 sm:px-6 sm:py-10">
      <h1 className="text-2xl font-semibold">{role === "doctor" ? "Doctor Panel" : "Patient Panel"}</h1>
      <p className="text-muted-foreground">
        Auto-routed using signed-in email: <span className="font-mono">{primaryEmail ?? "unknown"}</span>
      </p>
      <p className="text-muted-foreground">
        This role detection is currently email-pattern based. Replace with persisted role mapping when
        your backend user profile service is connected.
      </p>
      <p className="text-muted-foreground">
        Auth token available for FastAPI requests: {authToken ? "yes" : "no"}
      </p>
      <TestBackendConnection />
    </main>
  )
}
