import { Geist, Geist_Mono } from "next/font/google"
import { ClerkProvider } from "@clerk/nextjs"

import "./globals.css"
import { AppHeader } from "@/components/app-header"
import { PageTransition } from "@/components/page-transition"
import { ThemeProvider } from "@/components/theme-provider"
import { cn } from "@/lib/utils"
import { PageAuroraBackground } from "../components/page-aurora-background"

const geist = Geist({subsets:['latin'],variable:'--font-sans'})

const fontMono = Geist_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
})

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
            <div className="relative isolate min-h-dvh">
              <PageAuroraBackground />
              <div className="relative z-10">
                <AppHeader />
                <PageTransition>{children}</PageTransition>
              </div>
            </div>
          </ThemeProvider>
        </ClerkProvider>
      </body>
    </html>
  )
}
