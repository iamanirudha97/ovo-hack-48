import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
} from "recharts"

const platforms = [
  {
    key: "instagram",
    name: "Instagram",
    color: "#9276B7",
  },
  {
    key: "youtube",
    name: "YouTube",
    color: "#CC7265",
  },
  {
    key: "tiktok",
    name: "TikTok",
    color: "#5477B4",
  },
]

export default function PlatformChart({ campaigns }) {
  const data = platforms.map((platform) => ({
    ...platform,
    value: campaigns.filter(
      (campaign) => campaign.platform === platform.key
    ).length,
  }))

  const total = campaigns.length

  return (
    <section className="min-w-0">
      <div className="mb-8">
        <p className="eyebrow mb-3 text-muted-foreground">
          01 / Campaign analytics
        </p>

        <h2 className="section-title">
          Platform distribution.
        </h2>
      </div>

      <div className="relative h-[300px]">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="value"
              nameKey="name"
              innerRadius="68%"
              outerRadius="94%"
              paddingAngle={3}
              stroke="none"
              startAngle={90}
              endAngle={-270}
              animationDuration={800}
            >
              {data.map((entry) => (
                <Cell
                  key={entry.key}
                  fill={entry.color}
                />
              ))}
            </Pie>

            <Tooltip
              contentStyle={{
                backgroundColor: "#111110",
                border: "none",
                borderRadius: 0,
                padding: "10px 16px",
              }}
              itemStyle={{
                color: "#ffffff",
                fontSize: 13,
              }}
            />
          </PieChart>
        </ResponsiveContainer>

        <div
          className="pointer-events-none absolute inset-0
          flex flex-col items-center justify-center"
        >
          <span className="text-5xl font-medium tracking-tighter">
            {total}
          </span>

          <span className="eyebrow mt-2 text-muted-foreground">
            Campaigns
          </span>
        </div>
      </div>

      <div className="mt-8 space-y-4">
        {data.map((platform) => (
          <div
            key={platform.key}
            className="flex items-center justify-between
            border-b border-border pb-3"
          >
            <div className="flex items-center gap-3">
              <span
                className="size-2.5 rounded-full"
                style={{ backgroundColor: platform.color }}
              />

              <span className="text-sm">
                {platform.name}
              </span>
            </div>

            <div className="flex items-center gap-6">
              <span className="text-sm text-muted-foreground">
                {total
                  ? ((platform.value / total) * 100).toFixed(1)
                  : 0}
                %
              </span>

              <span className="w-8 text-right text-sm font-medium">
                {platform.value}
              </span>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}