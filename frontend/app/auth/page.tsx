import { redirect } from "next/navigation"

import { LoginForm } from "@/components/auth/login-form"
import { getServerSession } from "@/infrastructure/auth-api/server"
import { SignupForm } from "@/components/auth/signup-form"

type AuthPageProps = {
  searchParams: Promise<{ mode?: string }>
}

export default async function AuthPage({ searchParams }: AuthPageProps) {
  const session = await getServerSession()
  const params = await searchParams
  const mode = params.mode === "signup" ? "signup" : "signin"

  if (session) {
    redirect("/panel")
  }

  return (
    <main className="mx-auto flex min-h-[calc(100svh-57px)] w-full max-w-lg items-center px-4 py-8 sm:px-6 sm:py-10">
      {mode === "signup" ? <SignupForm className="w-full" /> : <LoginForm className="w-full" />}
    </main>
  )
}
