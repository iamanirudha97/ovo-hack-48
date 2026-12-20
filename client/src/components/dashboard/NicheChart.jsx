import { motion } from "framer-motion"

const colors = [
  "#5477B4",
  "#65947B",
  "#D49A48",
  "#9276B7",
  "#CC7265",
  "#608F99",
]

function formatNiche(value) {
  return value
    .split("_")
    .map(
      (word) =>
        word.charAt(0).toUpperCase() + word.slice(1)
    )
    .join(" ")
}

export default function NicheChart({ creators }) {
  const counts = creators.reduce((result, creator) => {
    const niche = creator.primary_niche

    result[niche] = (result[niche] ?? 0) + 1

    return result
  }, {})

  const data = Object.entries(counts)
    .map(([name, value]) => ({
      name: formatNiche(name),
      value,
    }))
    .sort((a, b) => b.value - a.value)

  const maximum = Math.max(
    ...data.map((item) => item.value),
    1
  )

  return (
    <section className="min-w-0">
      <div className="mb-8">
        <p className="eyebrow mb-3 text-muted-foreground">
          02 / Creator analytics
        </p>

        <h2 className="section-title">
          The creator landscape.
        </h2>
      </div>

      <div
        className="eyebrow mb-5 flex justify-between
        text-muted-foreground"
      >
        <span>Primary niche</span>
        <span>Creators</span>
      </div>

      <div className="space-y-4">
        {data.map((item, index) => (
          <div
            key={item.name}
            className="grid grid-cols-[105px_1fr_30px]
            items-center gap-4 sm:grid-cols-[130px_1fr_35px]"
          >
            <span className="text-sm">
              {item.name}
            </span>

            <div className="h-2.5 overflow-hidden bg-black/[0.05]">
              <motion.div
                initial={{ width: 0 }}
                animate={{
                  width: `${(item.value / maximum) * 100}%`,
                }}
                transition={{
                  duration: 0.6,
                  delay: index * 0.04,
                  ease: "easeOut",
                }}
                className="h-full"
                style={{
                  backgroundColor: colors[index % colors.length],
                }}
              />
            </div>

            <span className="text-right text-sm font-medium">
              {item.value}
            </span>
          </div>
        ))}
      </div>

      <div
        className="mt-7 flex justify-between
        border-t border-border pt-4"
      >
        <span className="eyebrow text-muted-foreground">
          {data.length} niches
        </span>

        <span className="eyebrow text-muted-foreground">
          {creators.length} creators
        </span>
      </div>
    </section>
  )
}