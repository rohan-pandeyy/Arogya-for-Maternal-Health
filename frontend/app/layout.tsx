import { Geist, Geist_Mono } from "next/font/google"

import "./globals.css"
import { AppHeader } from "@/components/layout/app-header"
import { PageTransition } from "@/components/visual/page-transition"
import { ThemeProvider } from "@/components/theme/theme-provider"
import { cn } from "@/lib/utils"
import { PageAuroraBackground } from "@/components/visual/page-aurora-background"

const geist = Geist({subsets:['latin'],variable:'--font-sans'})

export const metadata = {
  title: "Arogya for Maternal Health",
}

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
      <body suppressHydrationWarning>
        <ThemeProvider>
          <div className="relative isolate min-h-dvh">
            <PageAuroraBackground />
            <div className="relative z-10">
              <AppHeader />
              <PageTransition>{children}</PageTransition>
            </div>
          </div>
        </ThemeProvider>
      </body>
    </html>
  )
}
