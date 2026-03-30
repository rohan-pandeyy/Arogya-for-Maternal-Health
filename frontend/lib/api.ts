import { clearJwtToken, getJwtToken } from "@/lib/jwt-client"

function getApiBaseUrl() {
  const baseUrl = process.env.NEXT_PUBLIC_API_URL

  if (!baseUrl) {
    throw new Error("NEXT_PUBLIC_API_URL is not configured")
  }

  return baseUrl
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
