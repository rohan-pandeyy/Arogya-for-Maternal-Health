import jwt from "jsonwebtoken"

const JWT_EXPIRATION_SECONDS = 15 * 60

export type JwtClaims = {
  sub: string
  email: string
  role?: string
  iat: number
  exp: number
}

export function createJwtToken(claims: Omit<JwtClaims, "iat" | "exp">): string {
  const secret = process.env.JWT_SECRET

  if (!secret) {
    throw new Error("JWT_SECRET is required to sign tokens")
  }

  const issuedAt = Math.floor(Date.now() / 1000)
  const expiresAt = issuedAt + JWT_EXPIRATION_SECONDS

  return jwt.sign(
    {
      ...claims,
      iat: issuedAt,
      exp: expiresAt,
    },
    secret
  )
}
