import { motion } from "framer-motion"
import {
  CheckCircle2,
  AlertCircle,
  Sparkles,
} from "lucide-react"

const dimensions = [
  {
    key: "audience",
    label: "Audience alignment",
    maximum: 35,
    color: "#5477B4",
  },
  {
    key: "content",
    label: "Content compatibility",
    maximum: 25,
    color: "#9276B7",
  },
  {
    key: "performance",
    label: "Performance",
    maximum: 20,
    color: "#65947B",
  },
  {
    key: "commercial",
    label: "Commercial fit",
    maximum: 10,
    color: "#D49A48",
  },
  {
    key: "growth",
    label: "Growth opportunities",
    maximum: 10,
    color: "#CC7265",
  },
]

export default function MatchBreakdown({
  match,
  assessmentStatus,
  assessing,
}) {
  return (
    <div
      className="grid gap-10 bg-black/[0.025]
      px-5 py-8 md:px-10 lg:grid-cols-2"
    >
      {/* Deterministic scores */}
      <div>
        <p className="eyebrow mb-4 text-muted-foreground">
          Matching algorithm
        </p>

        <div className="mb-7 flex items-end justify-between">
          <h3 className="font-heading text-2xl italic">
            Score breakdown.
          </h3>

          <div>
            <span className="text-3xl font-medium tracking-tight">
              {match.scores.total_score.toFixed(2)}
            </span>

            <span className="text-sm text-muted-foreground">
              {" "}/ 100
            </span>
          </div>
        </div>

        <div className="space-y-5">
          {dimensions.map((dimension, index) => {
            const score = match.scores[dimension.key]

            const percentage =
              (score / dimension.maximum) * 100

            return (
              <div key={dimension.key}>
                <div
                  className="mb-2 flex items-center
                  justify-between gap-4"
                >
                  <span className="text-sm">
                    {dimension.label}
                  </span>

                  <span className="text-sm font-medium tabular-nums">
                    {score.toFixed(2)}

                    <span className="text-muted-foreground">
                      {" "}/ {dimension.maximum}
                    </span>
                  </span>
                </div>

                <div className="h-2 bg-black/[0.07]">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${percentage}%` }}
                    transition={{
                      duration: 0.5,
                      delay: index * 0.05,
                    }}
                    className="h-full"
                    style={{
                      backgroundColor: dimension.color,
                    }}
                  />
                </div>
              </div>
            )
          })}
        </div>

        <div
          className="mt-7 flex flex-wrap gap-5
          border-t border-border pt-5"
        >
          <div className="flex items-center gap-2">
            <CheckCircle2
              size={15}
              className="text-emerald-700"
            />

            <span className="text-xs">
              Eligibility verified
            </span>
          </div>

          <div className="flex items-center gap-2">
            {match.eligibility.available_at_start ? (
              <>
                <CheckCircle2
                  size={15}
                  className="text-emerald-700"
                />

                <span className="text-xs">
                  Available at campaign start
                </span>
              </>
            ) : (
              <>
                <AlertCircle
                  size={15}
                  className="text-amber-700"
                />

                <span className="text-xs">
                  Available after campaign start
                </span>
              </>
            )}
          </div>
        </div>
      </div>

      {/* AI assessment */}
      <div className="lg:border-l lg:border-border lg:pl-10">
        <div className="mb-4 flex items-center gap-2">
          <Sparkles size={15} />

          <p className="eyebrow text-muted-foreground">
            AI assessment
          </p>
        </div>

        <h3 className="font-heading mb-5 text-2xl italic">
          Why this creator?
        </h3>

        {assessing && (
          <div className="space-y-4">
            <div className="h-3 w-full animate-pulse bg-black/10" />
            <div className="h-3 w-5/6 animate-pulse bg-black/10" />
            <div className="h-3 w-4/6 animate-pulse bg-black/10" />

            <p className="text-sm text-muted-foreground">
              Analyzing creator compatibility...
            </p>
          </div>
        )}

        {!assessing && match.explanation && (
          <>
            <p className="text-sm leading-7">
              {match.explanation}
            </p>

            {match.strengths.length > 0 && (
              <div className="mt-6">
                <p className="eyebrow mb-3 text-emerald-800">
                  Strengths
                </p>

                <ul className="space-y-3">
                  {match.strengths.map((strength, index) => (
                    <li
                      key={index}
                      className="flex items-start gap-3
                      text-sm leading-6"
                    >
                      <CheckCircle2
                        size={15}
                        className="mt-1 shrink-0 text-emerald-700"
                      />

                      {strength}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}

        {!assessing && match.limitations.length > 0 && (
          <div className="mt-6">
            <p className="eyebrow mb-3 text-amber-800">
              Limitations
            </p>

            <ul className="space-y-3">
              {match.limitations.map((limitation, index) => (
                <li
                  key={index}
                  className="flex items-start gap-3
                  text-sm leading-6"
                >
                  <AlertCircle
                    size={15}
                    className="mt-1 shrink-0 text-amber-700"
                  />

                  {limitation}
                </li>
              ))}
            </ul>
          </div>
        )}

        {!assessing && !match.explanation && (
          <p className="text-sm leading-7 text-muted-foreground">
            {assessmentStatus === "fallback"
              ? "AI assessment unavailable. The original matching scores and rankings have been preserved."
              : "Generate AI assessments to explore creative compatibility, strengths and potential limitations."}
          </p>
        )}
      </div>
    </div>
  )
}