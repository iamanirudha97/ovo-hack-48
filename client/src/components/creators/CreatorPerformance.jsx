import {
  formatNumber,
  formatPercentage,
} from "@/lib/formatters"

export default function CreatorPerformance({ account }) {
  const performance = account.performance

  const metrics = [
    {
      label: "Followers",
      value: formatNumber(account.followers),
    },
    {
      label: "Engagement rate",
      value: formatPercentage(account.engagement_rate),
    },
    {
      label: "Average views",
      value:
        performance?.views != null
          ? formatNumber(Math.round(performance.views))
          : "—",
    },
    {
      label: "Average engagement",
      value:
        performance?.engagement != null
          ? formatPercentage(performance.engagement)
          : "—",
    },
    {
      label: "Follower growth",
      value:
        performance?.follower_growth != null
          ? formatPercentage(performance.follower_growth)
          : "—",
    },
  ]

  return (
    <section className="border-b border-foreground py-10">
      <p className="eyebrow mb-4 text-muted-foreground">
        02 / Performance analytics
      </p>

      <h2 className="section-title mb-8">
        The numbers.
      </h2>

      <div
        className="grid grid-cols-2 gap-y-8
        md:grid-cols-3 xl:grid-cols-5"
      >
        {metrics.map((metric) => (
          <div
            key={metric.label}
            className="pr-5 xl:border-r xl:border-border
            xl:px-7 xl:first:pl-0 xl:last:border-r-0"
          >
            <p className="eyebrow mb-4 text-muted-foreground">
              {metric.label}
            </p>

            <p
              className="text-3xl font-medium
              tracking-tighter md:text-4xl"
            >
              {metric.value}
            </p>
          </div>
        ))}
      </div>
    </section>
  )
}