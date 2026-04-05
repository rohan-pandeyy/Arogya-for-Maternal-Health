"use client"

import Image from "next/image"
import Link from "next/link"
import { useRouter } from "next/navigation"
import { ChevronRight, MessageCircle } from "lucide-react"

import { authClient } from "@/infrastructure/auth-api/client"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { SelectChatMethodDialog } from "@/components/marketing/select-chat-method-dialog"

type Testimonial = {
  name: string
  location: string
  quote: string
}

const testimonials: Testimonial[] = [
  {
    name: "Priya S.",
    location: "Pune",
    quote:
      "Arogya helped me stay calm through every trimester. The reminders and remote check-ins made my pregnancy journey safer.",
  },
  {
    name: "Ananya R.",
    location: "Nagpur",
    quote:
      "Whenever I had concerns, support was one message away. I felt guided and cared for at every step.",
  },
  {
    name: "Meera K.",
    location: "Nashik",
    quote:
      "The platform is easy to use, and my family doctor could monitor progress remotely. It gave us real peace of mind.",
  },
  {
    name: "Sneha P.",
    location: "Mumbai",
    quote:
      "From nutrition advice to timely alerts, Arogya kept me confident and informed during the whole journey.",
  },
]

function InitialAvatar({ name }: { name: string }) {
  const initials = name
    .split(" ")
    .filter(Boolean)
    .map((part) => part[0])
    .join("")
    .slice(0, 2)
    .toUpperCase()

  return (
    <div
      aria-hidden="true"
      className="flex size-10 items-center justify-center rounded-full bg-emerald-100 text-sm font-semibold text-emerald-700"
    >
      {initials}
    </div>
  )
}

export function HeroSection() {
  const router = useRouter()
  const { data: session } = authClient.useSession()
  const isSignedIn = Boolean(session)

  const loopingTestimonials = [...testimonials, ...testimonials]

  const handleStartJourney = () => {
    if (!isSignedIn) {
      router.push("/auth?mode=signin")
    }
  }

  return (
    <main className="relative z-0 overflow-hidden">
      <section className="mx-auto flex min-h-[calc(100svh-57px)] w-full max-w-6xl flex-col items-center justify-center px-4 pb-12 pt-10 sm:px-6 md:px-8">
        <div className="flex w-full flex-col items-center gap-5 text-center md:gap-6">
          <div className="animate-[heroFadeUp_700ms_ease-out_both]">
            <Image
              src="/AorgyaLogo.svg"
              alt="Arogya logo"
              width={140}
              height={140}
              priority
              className="mx-auto h-24 w-24 object-contain sm:h-28 sm:w-28 md:h-32 md:w-32"
            />
          </div>

          <div className="animate-[heroFadeUp_850ms_ease-out_both]">
            <Image
              src="/ArogyaBrandName.svg"
              alt="Arogya brand name"
              width={460}
              height={120}
              priority
              className="mx-auto h-auto w-64 object-contain sm:w-80 md:w-96"
            />
          </div>

          <h1 className="animate-[heroFadeUp_1s_ease-out_both] text-balance text-3xl font-semibold tracking-tight text-foreground sm:text-4xl md:text-5xl">
            <span className="font-[satisfy] italic">for</span>{" "}
            <span className="bg-linear-to-l from-gray-400 via-gray-400 to-gray-500 bg-clip-text text-transparent">Maternal Health</span>
          </h1>

          <p className="animate-[heroFadeUp_1.1s_ease-out_both] max-w-2xl text-base leading-relaxed sm:text-lg text-[#929292]">
            Remote monitoring, compassionate support, and expert guidance for safer pregnancy journeys.
          </p>

          <div className="animate-[heroFadeUp_1.2s_ease-out_both] pt-1">
            {isSignedIn ? (
              <SelectChatMethodDialog>
                <Button
                  type="button"
                  aria-label="Start your maternal health journey"
                  className="h-11 justify-center gap-2 rounded-full bg-transparent cursor-pointer px-5 text-primary ring-1 ring-[#00bf63]/40 transition-[background-color,color,box-shadow] hover:ring-2 hover:ring-[#00bf63]"
                >
                  <MessageCircle />
                  Start Your Journey
                </Button>
              </SelectChatMethodDialog>
            ) : (
              <Button
                type="button"
                aria-label="Start your maternal health journey"
                onClick={handleStartJourney}
                className="h-11 justify-center gap-2 rounded-full bg-transparent cursor-pointer px-5 text-primary ring-1 ring-[#00bf63]/40 transition-[background-color,color,box-shadow] hover:ring-2 hover:ring-[#00bf63]"
              >
                <MessageCircle />
                Start Your Journey
              </Button>
            )}
          </div>
        </div>

        <section
          className="mt-12 flex w-full flex-col gap-4 sm:mt-14"
          aria-label="Testimonials from mothers"
        >
          <div className="flex w-full flex-col gap-2 sm:flex-row sm:items-center sm:justify-between sm:gap-3">
            <h2 className="flex items-center gap-2 text-left text-2xl font-semibold tracking-tight text-foreground sm:text-3xl">
              <ChevronRight aria-hidden="true" className="size-5 shrink-0 text-[#00bf63]" />
              What Mothers Say
            </h2>

            <Link
              className="whitespace-nowrap text-sm font-medium text-muted-foreground transition-colors hover:text-foreground sm:self-auto"
              href="/testimonies"
            >
              View all -&gt;
            </Link>
          </div>

          <div className="relative overflow-hidden rounded-2xl">
            <div className="pointer-events-none absolute inset-y-0 left-0 z-10 w-10 bg-linear-to-r from-background to-transparent" />
            <div className="pointer-events-none absolute inset-y-0 right-0 z-10 w-10 bg-linear-to-l from-background to-transparent" />

            <div className="overflow-x-auto py-1 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
              <div className="flex w-max gap-4 pr-4 animate-[testimonialsMarquee_26s_linear_infinite] hover:paused">
                {loopingTestimonials.map((item, index) => (
                  <Card
                    key={`${item.name}-${index}`}
                    className="w-72 rounded-2xl border-emerald-100/80 bg-card/95 transition-[border-color,box-shadow] duration-300 hover:border-[#00bf63]/70 hover:ring-2 hover:ring-[#00bf63] sm:w-80"
                  >
                    <CardHeader className="flex flex-row items-center gap-3 pb-2">
                      <InitialAvatar name={item.name} />
                      <div className="flex flex-col gap-0.5">
                        <CardTitle className="text-base leading-tight">{item.name}</CardTitle>
                        <CardDescription>{item.location}</CardDescription>
                      </div>
                    </CardHeader>
                    <CardContent>
                      <p className="line-clamp-3 text-sm leading-relaxed text-muted-foreground">
                        {item.quote}
                      </p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          </div>
        </section>
      </section>
    </main>
  )
}