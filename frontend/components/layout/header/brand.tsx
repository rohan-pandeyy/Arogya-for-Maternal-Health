import Link from "next/link"

export function AppHeaderBrand() {
  return (
    <Link
      aria-label="Arogya for Maternal Health"
      className="flex shrink-0 items-center gap-2"
      href="/"
    >
      <img
        alt=""
        aria-hidden="true"
        className="h-8 w-auto shrink-0 transform translate-y-1"
        src="/ArogyaBrandName.svg"
      />
      <span className="font-[satisfy] text-lg leading-none italic">for</span>
      <span className="text-lg font-medium leading-none text-foreground">
        Maternal Health
      </span>
    </Link>
  )
}
