import { MapPin, Languages } from "lucide-react"

import { formatLabel } from "@/lib/formatters"

export default function CreatorOverview({ creator }) {
  const groups = [
    {
      label: "Primary niche",
      values: [creator.primary_niche],
    },
    {
      label: "Secondary niches",
      values: creator.secondary_niches,
    },
    {
      label: "Content styles",
      values: creator.content_styles,
    },
    {
      label: "Growth interests",
      values: creator.growth_interests,
    },
  ]

  return (
    <section className="border-b border-foreground py-8">
      <div className="mb-8 border-b border-foreground pb-7">
        <p className="eyebrow mb-4 text-muted-foreground">
          Creator profile / {creator.creator_id}
        </p>

        <h1 className="page-title">
          {creator.name}
          <span className="text-ovo-red">.</span>
        </h1>

        <div
          className="mt-6 flex flex-wrap items-center
          gap-6 text-sm text-muted-foreground"
        >
          <span className="flex items-center gap-2">
            <MapPin size={15} />
            {creator.country}
          </span>

          <span className="flex items-center gap-2">
            <Languages size={15} />
            {creator.languages.join(", ")}
          </span>

          {creator.open_to_new_categories && (
            <span className="flex items-center gap-2">
              <span className="size-2 rounded-full bg-emerald-600" />
              Open to new categories
            </span>
          )}
        </div>
      </div>

      <div
        className="grid gap-10 py-4
        lg:grid-cols-[1fr_1.2fr] lg:gap-0"
      >
        <div className="lg:border-r lg:border-border lg:pr-14">
          <p className="eyebrow mb-4 text-muted-foreground">
            01 / Biography
          </p>

          <h2 className="section-title mb-5">
            About the creator.
          </h2>

          <p className="max-w-2xl text-sm leading-7">
            {creator.bio || "Biography unavailable."}
          </p>
        </div>

        <div
          className="grid gap-7 sm:grid-cols-2
          lg:pl-14"
        >
          {groups.map((group) => (
            <div key={group.label}>
              <p className="eyebrow mb-3 text-muted-foreground">
                {group.label}
              </p>

              <div className="flex flex-wrap gap-2">
                {group.values.length > 0 ? (
                  group.values.map((value) => (
                    <span
                      key={value}
                      className="border border-black/20
                      px-3 py-1.5 text-xs"
                    >
                      {formatLabel(value)}
                    </span>
                  ))
                ) : (
                  <span className="text-sm text-muted-foreground">
                    —
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}