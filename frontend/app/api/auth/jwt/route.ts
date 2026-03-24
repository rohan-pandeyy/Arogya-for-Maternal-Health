import { NextResponse } from "next/server"

import { getServerSession } from "@/lib/server-auth"
import { createJwtToken } from "@/lib/jwt"

export async function POST() {
  const session = await getServerSession()

  if (!session?.user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 })
  }

  const token = createJwtToken({
    sub: session.user.id,
    email: session.user.email,
    role: session.user.role,
  })

  return NextResponse.json({ token })
}
