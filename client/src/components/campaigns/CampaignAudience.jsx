import { formatLabel } from "@/lib/formatters"

export default function CampaignAudience({ campaign }) {
  const groups = [
    {
      label: "Age groups",
      values: campaign.target_age_groups,
    },
    {
      label: "Geographies",
      values: campaign.target_geographies,
    },
    {
      label: "Interests",
      values: campaign.target_interests,
    },
    {
      label: "Behaviors",
      values: campaign.target_behaviors,
    },
    {
      label: "Viewing windows",
      values: campaign.target_time_windows,
    },
    {
      label: "Content styles",
      values: campaign.preferred_content_styles,
    },
  ]

  return (
    <section className="border-b border-foreground py-10">
      <p className="eyebrow mb-4 text-muted-foreground">
        03 / Audience intelligence
      </p>

      <h2 className="section-title mb-8">
        The target audience.
      </h2>

      <div
        className="grid gap-x-10 gap-y-8
        sm:grid-cols-2 lg:grid-cols-3"
      >
        {groups.map((group) => (
          <div key={group.label}>
            <p className="eyebrow mb-3 text-muted-foreground">
              {group.label}
            </p>

            <div className="flex flex-wrap gap-2">
              {group.values.map((value) => (
                <span
                  key={value}
                  className="border border-black/20
                  px-3 py-1.5 text-xs"
                >
                  {formatLabel(value)}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}