import { Link, useParams } from "react-router-dom"
import { ArrowLeft } from "lucide-react"

import CreatorOverview from "@/components/creators/CreatorOverview"
import CreatorPerformance from "@/components/creators/CreatorPerformance"
import AudienceInsights from "@/components/creators/AudienceInsights"
import CreatorRates from "@/components/creators/CreatorRates"

import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"

import useCreatorDetails from "@/hooks/useCreatorDetails"
import { formatLabel } from "@/lib/formatters"

export default function CreatorDetails() {
  const { creatorId } = useParams()

  return (
    <CreatorContent
      key={creatorId}
      creatorId={creatorId}
    />
  )
}

function CreatorContent({ creatorId }) {
  const {
    creator,
    account,
    accountId,
    setAccountId,
    loading,
    error,
  } = useCreatorDetails(creatorId)

  return (
    <>
      <div className="pt-8">
        <Link
          to="/creators"
          className="eyebrow inline-flex items-center
          gap-2 text-muted-foreground
          transition-colors hover:text-ovo-red"
        >
          <ArrowLeft size={15} />
          All creators
        </Link>
      </div>

      {loading && (
        <div className="space-y-8 py-10">
          <Skeleton className="h-24 w-2/3" />
          <Skeleton className="h-48 w-full" />
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-72 w-full" />
        </div>
      )}

      {error && (
        <div className="py-12">
          <p className="mb-5 text-destructive">
            {error.message}
          </p>

          <Button onClick={() => window.location.reload()}>
            Try again
          </Button>
        </div>
      )}

      {!loading && !error && creator && (
        <>
          <CreatorOverview creator={creator} />

          <div
            className="flex flex-wrap items-center
            justify-between gap-5 border-b
            border-foreground py-6"
          >
            <p className="eyebrow text-muted-foreground">
              Platform accounts / {creator.accounts.length}
            </p>

            <div className="flex flex-wrap gap-2">
              {creator.accounts.map((item) => (
                <button
                  key={item.account_id}
                  onClick={() => setAccountId(item.account_id)}
                  aria-pressed={accountId === item.account_id}
                  className={`border px-5 py-3 text-[11px]
                  uppercase tracking-[0.14em]
                  transition-colors duration-200 ${
                    accountId === item.account_id
                      ? "border-black bg-black text-white"
                      : "border-black/25 hover:border-black"
                  }`}
                >
                  {formatLabel(item.platform)}
                </button>
              ))}
            </div>
          </div>

          {account ? (
            <div key={account.account_id}>
              <CreatorPerformance account={account} />

              <AudienceInsights account={account} />

              <CreatorRates account={account} />
            </div>
          ) : (
            <p className="py-10 text-muted-foreground">
              No platform accounts available.
            </p>
          )}
        </>
      )}
    </>
  )
}