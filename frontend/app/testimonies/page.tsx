import Link from "next/link"

const testimonies = [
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

export default function TestimoniesPage() {
  return (
    <main className="mx-auto flex w-full max-w-6xl flex-col gap-8 px-4 py-12 sm:px-6 md:px-8">
      <header className="flex flex-col gap-3">
        <Link
          className="w-fit text-sm font-medium text-muted-foreground transition-colors hover:text-foreground"
          href="/"
        >
          &lt;- Back to home
        </Link>
        <p className="text-sm font-medium uppercase tracking-[0.2em] text-[#00bf63]">
          Testimonials
        </p>
        <h1 className="text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">
          What mothers say
        </h1>
        <p className="max-w-2xl text-base leading-relaxed text-muted-foreground">
          Stories from mothers using Arogya for safer, calmer pregnancy journeys.
        </p>
      </header>

      <section className="grid gap-4 grid-cols-[repeat(auto-fit,minmax(22rem,1fr))]">
        {testimonies.map((testimonial) => (
          <article
            key={`${testimonial.name}-${testimonial.location}`}
            className="rounded-2xl border border-border bg-card p-5 shadow-sm animate-[heroFadeUp_850ms_ease-out_both]"
          >
            <div className="flex items-center gap-3">
              <InitialAvatar name={testimonial.name} />
              <div>
                <h2 className="text-base font-semibold text-foreground">
                  {testimonial.name}
                </h2>
                <p className="text-sm text-muted-foreground">{testimonial.location}</p>
              </div>
            </div>
            <p className="mt-4 text-sm leading-relaxed text-muted-foreground">
              {testimonial.quote}
            </p>
          </article>
        ))}
      </section>
    </main>
  )
}