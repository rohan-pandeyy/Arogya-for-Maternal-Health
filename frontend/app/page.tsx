import Link from "next/link"

import { Button } from "@/components/ui/button"

export default function Page() {
  return (
    <main className="mx-auto flex min-h-[calc(100svh-57px)] w-full max-w-3xl flex-col justify-center gap-8 px-6">
      <section className="space-y-3">
        <h1 className="text-2xl font-semibold">Maternal Health Platform</h1>
        <p className="text-muted-foreground">
          One unified sign-in and sign-up flow is enabled. Signed-in users are automatically routed to
          the correct panel based on registered email pattern.
        </p>
      </section>
      <section className="flex flex-wrap gap-3">
        <Button asChild>
          <Link href="/auth?mode=signin">Continue</Link>
        </Button>
      </section>
      <p className="text-sm text-muted-foreground">Tip: Press <kbd>d</kbd> to toggle dark mode.</p>
    </main>
  )
}
