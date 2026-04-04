import { apiFetch } from "@/infrastructure/auth-api/client"

export type ChatProcessPayload = {
  message: string
  conversation_id?: string
  title?: string
}

export type ChatProcessResult = {
  conversation_id: string
  message_id: string
  ai_message_id: string
  response: string
  summary: string
  key_entities: string[]
  retrieved_chunks: number
  requires_google_auth?: boolean
  auth_url?: string | null
}

async function resolveOAuthAuthUrl(authUrl: string) {
  if (authUrl.startsWith("http://") || authUrl.startsWith("https://")) {
    return authUrl
  }

  const response = await apiFetch(authUrl)
  if (!response.ok) {
    throw new Error("Unable to start Google OAuth flow")
  }

  const payload = (await response.json()) as { auth_url?: string }
  if (!payload.auth_url) {
    throw new Error("Google OAuth URL missing in response")
  }

  return payload.auth_url
}

export async function processChat(payload: ChatProcessPayload): Promise<ChatProcessResult> {
  const response = await apiFetch("/chat/process", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    const message = await response.text()
    throw new Error(`Chat request failed: ${response.status} ${message}`)
  }

  const data = (await response.json()) as ChatProcessResult

  if (data.requires_google_auth && data.auth_url) {
    const googleAuthUrl = await resolveOAuthAuthUrl(data.auth_url)
    window.location.assign(googleAuthUrl)
  }

  return data
}
