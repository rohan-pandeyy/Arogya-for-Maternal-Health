import Link from "next/link"
import { useRouter } from "next/navigation"

import { AvatarDropdown } from "@/components/navigation/avatar"
import { authClient } from "@/infrastructure/auth-api/client"

const navButtonClass =
  "inline-flex items-center rounded-md border border-border bg-background px-3 py-1.5 text-sm text-foreground transition-colors hover:bg-muted"

export function AppHeaderUserMenu() {
  const router = useRouter()
  const { data: session } = authClient.useSession()

  const handleSignOut = async () => {
    await authClient.signOut({
      fetchOptions: {
        onSuccess: () => {
          router.push("/auth?mode=signin")
        },
      },
    })
  }

  if (!session) {
    return (
      <Link className={navButtonClass} href="/auth?mode=signin">
        Sign In
      </Link>
    )
  }

  return <AvatarDropdown email={session.user.email ?? undefined} onSignOut={handleSignOut} />
}
