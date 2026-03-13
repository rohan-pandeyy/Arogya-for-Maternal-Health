import { Geist, Geist_Mono } from "next/font/google"
import {
  ClerkProvider,
  Show,
  UserButton,
} from "@clerk/nextjs"
import Link from "next/link"

import "./globals.css"
import { ThemeProvider } from "@/components/theme-provider"
import { cn } from "@/lib/utils"

const geist = Geist({subsets:['latin'],variable:'--font-sans'})

const fontMono = Geist_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
})

const navButtonClass = "inline-flex items-center rounded-md border px-3 py-1.5 text-sm hover:bg-muted"

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={cn("antialiased", fontMono.variable, "font-sans", geist.variable)}
    >
      <body>
        <ClerkProvider>
          <ThemeProvider>
            <header className="flex items-center justify-between border-b px-6 py-3">
              <p className="font-medium">Arogya Maternal Health</p>
              <div className="flex items-center gap-2">
                <Show when="signed-out">
                  <Link className={navButtonClass} href="/auth?mode=signin">
                    Sign In
                  </Link>
                  <Link className={navButtonClass} href="/auth?mode=signup">
                    Sign Up
                  </Link>
                </Show>
                <Show when="signed-in">
                  <UserButton />
                </Show>
              </div>
            </header>
            {children}
          </ThemeProvider>
        </ClerkProvider>
      </body>
    </html>
  )
}
