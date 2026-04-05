import Image from "next/image"
import Link from "next/link"

export function AppHeaderBrand() {
  return (
    <Link
      aria-label="Arogya for Maternal Health"
      className="flex min-w-0 items-center gap-2"
      href="/"
    >
      <Image
        alt=""
        aria-hidden="true"
        className="h-8 w-auto shrink-0 translate-y-1"
        src="/ArogyaBrandName.svg"
        width={160}
        height={40}
      />
      <span className="hidden text-lg leading-none italic font-[satisfy] sm:inline">
        for
      </span>
      <span className="hidden min-w-0 truncate text-lg font-medium leading-none text-foreground sm:inline">
        Maternal Health
      </span>
    </Link>
  )
}
