import { createAuthClient } from "better-auth/react"

const REFRESH_SKEW_SECONDS = 60

type JwtCache = {
  token: string
  exp: number
}

let cachedJwt: JwtCache | null = null

export const authClient = createAuthClient({
  baseURL: process.env.NEXT_PUBLIC_BASE_URL,
})

function getApiBaseUrl() {
  const baseUrl = process.env.NEXT_PUBLIC_API_URL

  if (!baseUrl) {
    throw new Error("NEXT_PUBLIC_API_URL is not configured")
  }

  return baseUrl
}

function getUnixTimeSeconds() {
  return Math.floor(Date.now() / 1000)
}

function base64UrlDecode(value: string) {
  const normalized = value.replace(/-/g, "+").replace(/_/g, "/")
  const padded = normalized.padEnd(Math.ceil(normalized.length / 4) * 4, "=")

  if (typeof atob === "function") {
    return atob(padded)
  }

  return Buffer.from(padded, "base64").toString("utf-8")
}

function getJwtExpiration(token: string) {
  const parts = token.split(".")

  if (parts.length !== 3) {
    return 0
  }

  try {
    const payload = JSON.parse(base64UrlDecode(parts[1])) as { exp?: number }
    return payload.exp ?? 0
  } catch {
    return 0
  }
}

function buildApiUrl(path: string) {
  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path
  }

  const baseUrl = getApiBaseUrl()
  const baseWithSlash = baseUrl.endsWith("/") ? baseUrl : `${baseUrl}/`
  const normalizedPath = path.startsWith("/") ? path.slice(1) : path
  return new URL(normalizedPath, baseWithSlash).toString()
}

async function requestJwtToken(): Promise<string> {
  const response = await fetch("/api/auth/jwt", {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
  })

  if (!response.ok) {
    throw new Error("Unable to fetch JWT token")
  }

  const data = (await response.json()) as { token?: string }

  if (!data.token) {
    throw new Error("JWT token missing in response")
  }

  return data.token
}

export async function getJwtToken(): Promise<string> {
  const now = getUnixTimeSeconds()

  if (cachedJwt && cachedJwt.exp - REFRESH_SKEW_SECONDS > now) {
    return cachedJwt.token
  }

  const token = await requestJwtToken()
  const exp = getJwtExpiration(token)

  cachedJwt = {
    token,
    exp,
  }

  return token
}

export function clearJwtToken() {
  cachedJwt = null
}

async function requestWithJwt(path: string, init?: RequestInit) {
  const token = await getJwtToken()

  return fetch(buildApiUrl(path), {
    ...init,
    headers: {
      ...(init?.headers ?? {}),
      Authorization: `Bearer ${token}`,
    },
  })
}

export async function apiFetch(path: string, init?: RequestInit) {
  let response = await requestWithJwt(path, init)

  if (response.status !== 401) {
    return response
  }

  clearJwtToken()
  response = await requestWithJwt(path, init)

  return response
}
