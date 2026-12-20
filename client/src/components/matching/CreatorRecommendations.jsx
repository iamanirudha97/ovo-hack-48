import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"

import {
  ArrowUpRight,
  ChevronDown,
  Sparkles,
  LoaderCircle,
  Check,
} from "lucide-react"

import { Button } from "@/components/ui/button"

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

import MatchBreakdown from "@/components/matching/MatchBreakdown"
import {
  formatLabel,
  formatCurrency,
} from "@/lib/formatters"
import { startNegotiation } from "@/api/negotiations"

export default function CreatorRecommendations({
  campaignId,
  recommendations,
  topK,
  setTopK,
  assessing,
  assessmentStatus,
  assessmentError,
  generateAssessments,
}) {
  const [expandedId, setExpandedId] = useState(null)

  const navigate = useNavigate()

const [startingAccountId, setStartingAccountId] = useState(null)
const [negotiationError, setNegotiationError] = useState(null)

async function handleStartNegotiation(accountId) {
  if (startingAccountId !== null || assessing) return

  try {
    setStartingAccountId(accountId)
    setNegotiationError(null)

    const conversation = await startNegotiation(
      campaignId,
      accountId
    )

    navigate(
      `/conversations?conversation=${encodeURIComponent(
        conversation.conversation_id
      )}`
    )
  } catch (error) {
    setNegotiationError(error.message)
  } finally {
    setStartingAccountId(null)
  }
}

  function toggleCreator(accountId) {
    setExpandedId((previous) =>
      previous === accountId ? null : accountId
    )
  }

  async function handleAssessment() {
    if (!expandedId && recommendations.length > 0) {
      setExpandedId(
        recommendations[0].eligibility.account_id
      )
    }

    await generateAssessments()
  }

  return (
    <section className="py-10">
      <div
        className="mb-8 flex flex-wrap items-end
        justify-between gap-5"
      >
        <div>
          <p className="eyebrow mb-4 text-muted-foreground">
            04 / Creator matching
          </p>

          <h2 className="section-title">
            Recommended creators.
          </h2>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <Select
            value={String(topK)}
            disabled={assessing}
            onValueChange={(value) => {
              setExpandedId(null)
              setTopK(Number(value))
            }}
          >
            <SelectTrigger
              aria-label="Number of recommendations"
              className="w-[150px] rounded-none
              border-black/25 bg-transparent
              shadow-none data-[size=default]:h-10"
            >
              <SelectValue />
            </SelectTrigger>

            <SelectContent className="rounded-none">
              {[3, 5, 10].map((value) => (
                <SelectItem
                  key={value}
                  value={String(value)}
                >
                  Top {value} creators
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Button
            onClick={handleAssessment}
            disabled={
              assessing ||
              recommendations.length === 0 ||
              assessmentStatus === "completed"
            }
            className="h-10 rounded-none px-5
            text-[11px] uppercase tracking-widest"
          >
            {assessing ? (
              <>
                <LoaderCircle
                  size={15}
                  className="animate-spin"
                />
                Analyzing...
              </>
            ) : assessmentStatus === "completed" ? (
              <>
                <Check size={15} />
                Assessment complete
              </>
            ) : (
              <>
                <Sparkles size={15} />
                Generate AI assessments
              </>
            )}
          </Button>
        </div>
      </div>

      {assessmentError && (
        <div
          role="alert"
          className="mb-6 border border-red-300
          bg-red-50 p-4 text-sm text-red-800"
        >
          {assessmentError.message}
          {" "}Original recommendations are still available.
        </div>
      )}

      {assessmentStatus === "fallback" && (
        <div
          className="mb-6 border border-amber-300
          bg-amber-50 p-4 text-sm text-amber-900"
        >
          AI assessment unavailable. Displaying the
          original matching results.
        </div>
      )}

      {assessmentStatus === "completed" && (
        <div
          className="mb-6 flex items-center gap-2
          text-sm text-emerald-800"
        >
          <Check size={16} />
          AI assessments generated. Expand a creator
          to view insights.
        </div>
      )}

      {recommendations.length === 0 && (
        <p className="py-12 text-center text-muted-foreground">
          No eligible creators found for this campaign.
        </p>
      )}

      <div className="border-t border-foreground">
        {recommendations.map((match, index) => {
          const accountId = match.eligibility.account_id
          const expanded = expandedId === accountId

          return (
            <article
              key={accountId}
              className="border-b border-border"
            >
              <div
                className="grid items-center gap-5 py-6
                lg:grid-cols-[55px_1.1fr_1fr_0.45fr_0.85fr_75px]"
              >
                <span
                  className="font-heading text-3xl
                  italic text-muted-foreground"
                >
                  {String(index + 1).padStart(2, "0")}
                </span>

                <div>
                  <button
                    onClick={() => toggleCreator(accountId)}
                    aria-expanded={expanded}
                    className="text-left text-lg font-medium
                    tracking-tight underline-offset-4
                    hover:underline"
                  >
                    {match.creator_name}
                  </button>

                  <p className="mt-1 text-xs text-muted-foreground">
                    {formatLabel(match.platform)}
                  </p>
                </div>

                <div>
                  <div
                    className="mb-2 flex items-center
                    justify-between gap-3"
                  >
                    <span className="eyebrow text-muted-foreground">
                      Match score
                    </span>

                    <span className="text-sm font-medium tabular-nums">
                      {match.scores.total_score.toFixed(2)}

                      <span className="text-muted-foreground">
                        {" "}/ 100
                      </span>
                    </span>
                  </div>

                  <div className="h-1.5 bg-black/[0.08]">
                    <div
                      className="h-full bg-foreground
                      transition-all duration-500"
                      style={{
                        width: `${match.scores.total_score}%`,
                      }}
                    />
                  </div>
                </div>

                <div className="lg:pl-6">
                  <p className="eyebrow mb-1.5 text-muted-foreground">
                    Asking rate
                  </p>

                  <p className="text-lg font-medium tracking-tight tabular-nums">
                    {formatCurrency(
                      match.asking_rate,
                      match.currency
                    )}
                  </p>
                </div>

                <div className="lg:pl-4">
                  <div className="flex items-center gap-2">
                    <span
                      className={`size-2 shrink-0 rounded-full ${
                        match.eligibility.negotiation_required
                          ? "bg-amber-500"
                          : "bg-emerald-600"
                      }`}
                    />

                    <span className="text-sm">
                      {match.eligibility.negotiation_required
                        ? "Negotiation required"
                        : "Within budget"}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-5">
                  <Link
                    to={`/creators/${match.eligibility.creator_id}`}
                    aria-label={`View ${match.creator_name} profile`}
                    title="View creator profile"
                    className="transition-colors hover:text-ovo-red"
                  >
                    <ArrowUpRight size={19} />
                  </Link>

                  <button
                    onClick={() => toggleCreator(accountId)}
                    aria-label={`Toggle ${match.creator_name} score breakdown`}
                    aria-expanded={expanded}
                    title="View score breakdown"
                  >
                    <ChevronDown
                      size={20}
                      className={`transition-transform duration-300 ${
                        expanded ? "rotate-180" : ""
                      }`}
                    />
                  </button>
                </div>
              </div>

              {expanded && (
                <div className="pb-6">
                  <MatchBreakdown
                    match={match}
                    assessing={assessing}
                    assessmentStatus={assessmentStatus}
                  />

                  <Button
                    onClick={() => handleStartNegotiation(accountId)}
                    disabled={startingAccountId !== null || assessing}
                    className="mt-6 h-10 rounded-none px-5 text-[11px] uppercase tracking-widest"
                  >
                    {startingAccountId === accountId ? (
                      <>
                        <LoaderCircle size={15} className="animate-spin" />
                        Starting negotiation...
                      </>
                    ) : (
                      "Start Negotiation"
                    )}
                  </Button>

                  {negotiationError && (
                    <p role="alert" className="mt-3 text-sm text-destructive">
                      {negotiationError}
                    </p>
                  )}
                </div>
              )}
            </article>
          )
        })}
      </div>

      <p className="mt-5 text-xs leading-6 text-muted-foreground">
        Rankings are calculated using weighted matching scores.
        AI assessments provide additional context without
        changing creator rankings.
      </p>
    </section>
  )
}