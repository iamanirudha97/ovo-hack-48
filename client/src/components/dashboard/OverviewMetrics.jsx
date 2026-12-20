import { ArrowUpRight } from "lucide-react"
import { Link } from "react-router-dom"

export default function OverviewMetrics({
  campaigns,
  creators,
  brands,
  negotiations,
}) {
  const metrics = [
    {
      label: "Campaigns",
      value: campaigns.length,
      path: "/campaigns",
    },
    {
      label: "Creators",
      value: creators.length,
      path: "/creators",
    },
    {
      label: "Brands",
      value: brands.length,
    },
    {
      label: "Conversations",
      value: negotiations.length,
      path: "/conversations",
    },
  ]

  return (
    <section
      className="grid grid-cols-2 border-b border-foreground
      py-8 lg:grid-cols-4"
    >
      {metrics.map((metric) => (
        <div
          key={metric.label}
          className="border-border px-5 py-4
          odd:border-r lg:border-r lg:px-8
          lg:first:pl-0 lg:last:border-r-0"
        >
          <div className="flex items-center justify-between">
            <span className="eyebrow text-muted-foreground">
              {metric.label}
            </span>

            {metric.path && (
              <Link
                to={metric.path}
                aria-label={`View ${metric.label}`}
                className="transition-colors hover:text-ovo-red"
              >
                <ArrowUpRight size={18} />
              </Link>
            )}
          </div>

          <p
            className="mt-4 text-5xl font-medium
            tracking-tighter md:text-6xl"
          >
            {metric.value.toLocaleString()}
            <span className="text-ovo-red">.</span>
          </p>
        </div>
      ))}
    </section>
  )
}