import { motion } from "framer-motion"

import {
  formatLabel,
  formatPercentage,
  formatDate,
} from "@/lib/formatters"

function DistributionChart({
  title,
  data,
  color,
  sort = false,
  limit,
  interestScores = false,
}) {
  let entries = Object.entries(data ?? {})

  if (sort) {
    entries.sort((a, b) => b[1] - a[1])
  }

  if (limit) {
    entries = entries.slice(0, limit)
  }

  return (
    <div className="min-w-0">
      <h3 className="font-heading mb-6 text-2xl italic">
        {title}
      </h3>

      <div className="space-y-5">
        {entries.map(([label, value], index) => (
          <div key={label}>
            <div
              className="mb-2 flex items-center
              justify-between gap-4"
            >
              <span className="text-sm">
                {formatLabel(label)}
              </span>

              <span className="text-sm font-medium tabular-nums">
                {interestScores
                  ? `${(value * 100).toFixed(1)} / 100`
                  : formatPercentage(value)}
              </span>
            </div>

            <div className="h-2 bg-black/[0.07]">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${value * 100}%` }}
                transition={{
                  duration: 0.5,
                  delay: index * 0.04,
                }}
                className="h-full"
                style={{ backgroundColor: color }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default function AudienceInsights({ account }) {
  const audience = account.audience

  if (!audience) {
    return (
      <section className="border-b border-foreground py-10">
        <p className="text-muted-foreground">
          Audience data unavailable.
        </p>
      </section>
    )
  }

  return (
    <section className="border-b border-foreground py-10">
      <div
        className="mb-10 flex flex-wrap items-end
        justify-between gap-4"
      >
        <div>
          <p className="eyebrow mb-4 text-muted-foreground">
            03 / Audience intelligence
          </p>

          <h2 className="section-title">
            The audience.
          </h2>
        </div>

        <span className="eyebrow text-muted-foreground">
          Snapshot / {formatDate(audience.snapshot_date)}
        </span>
      </div>

      <div
        className="grid gap-12
        md:grid-cols-2 xl:grid-cols-4"
      >
        <DistributionChart
          title="Age groups."
          data={audience.age_distribution}
          color="#5477B4"
        />

        <DistributionChart
          title="Geography."
          data={audience.geographic_distribution}
          color="#65947B"
          sort
        />

        <DistributionChart
          title="Viewing activity."
          data={audience.activity_distribution}
          color="#9276B7"
        />

        <DistributionChart
          title="Top interests."
          data={audience.audience_interests}
          color="#D49A48"
          sort
          limit={6}
          interestScores
        />
      </div>

      <div className="mt-12 border-t border-border pt-7">
        <p className="eyebrow mb-4 text-muted-foreground">
          Audience behaviors
        </p>

        <div className="flex flex-wrap gap-2">
          {audience.audience_behaviors.map((behavior) => (
            <span
              key={behavior}
              className="border border-black/20
              px-3 py-2 text-xs"
            >
              {formatLabel(behavior)}
            </span>
          ))}
        </div>
      </div>
    </section>
  )
}