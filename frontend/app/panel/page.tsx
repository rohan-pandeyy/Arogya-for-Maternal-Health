import { auth, currentUser } from "@clerk/nextjs/server"
import { redirect } from "next/navigation"

function getRoleFromEmail(email: string): "doctor" | "patient" {
  const doctorEmailSignals = ["doctor", "dr.", "@hospital.", "@clinic.", "@med."]
  const lowered = email.toLowerCase()
  return doctorEmailSignals.some((signal) => lowered.includes(signal)) ? "doctor" : "patient"
}

export default async function PanelPage() {
  const { userId } = await auth()

  if (!userId) {
    redirect("/auth?mode=signin")
  }

  const user = await currentUser()
  const primaryEmail = user?.emailAddresses?.find((entry) => entry.id === user.primaryEmailAddressId)
    ?.emailAddress

  const role = getRoleFromEmail(primaryEmail ?? "")

  return (
    <main className="mx-auto flex min-h-[calc(100svh-57px)] w-full max-w-4xl flex-col gap-4 px-6 py-10">
      <h1 className="text-2xl font-semibold">{role === "doctor" ? "Doctor Panel" : "Patient Panel"}</h1>
      <p className="text-muted-foreground">
        Auto-routed using signed-in email: <span className="font-mono">{primaryEmail ?? "unknown"}</span>
      </p>
      <p className="text-muted-foreground">
        This role detection is currently email-pattern based. Replace with persisted role mapping when
        your backend user profile service is connected.
      </p>
    </main>
  )
}
