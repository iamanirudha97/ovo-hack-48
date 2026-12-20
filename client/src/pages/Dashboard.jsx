import PageHeader from "@/components/layout/PageHeader"

import OverviewMetrics from "@/components/dashboard/OverviewMetrics"
import PlatformChart from "@/components/dashboard/PlatformChart"
import NicheChart from "@/components/dashboard/NicheChart"
import CampaignPreview from "@/components/dashboard/CampaignPreview"
import NegotiationPreview from "@/components/dashboard/NegotiationPreview"

import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"

import useDashboard from "@/hooks/useDashboard"

export default function Dashboard() {
  const {
    campaigns,
    creators,
    brands,
    negotiations,
    loading,
    error,
  } = useDashboard()

  return (
    <>
      <PageHeader title="The overview." />

      {loading && (
        <div className="space-y-10">
          <div className="grid grid-cols-2 gap-6 lg:grid-cols-4">
            {Array.from({ length: 4 }).map((_, index) => (
              <Skeleton
                key={index}
                className="h-32 w-full"
              />
            ))}
          </div>

          <div className="grid gap-8 lg:grid-cols-2">
            <Skeleton className="h-[450px] w-full" />
            <Skeleton className="h-[450px] w-full" />
          </div>

          <Skeleton className="h-64 w-full" />
        </div>
      )}

      {error && (
        <div className="py-12">
          <p className="mb-4 text-destructive">
            {error.message}
          </p>

          <Button onClick={() => window.location.reload()}>
            Try again
          </Button>
        </div>
      )}

      {!loading && !error && (
        <>
          <OverviewMetrics
            campaigns={campaigns}
            creators={creators}
            brands={brands}
            negotiations={negotiations}
          />

          <div
            className="grid grid-cols-1 gap-12
            border-b border-foreground py-12
            lg:grid-cols-[0.9fr_1.1fr] lg:gap-0"
          >
            <div
              className="min-w-0 border-b border-border
              pb-10 lg:border-r lg:border-b-0
              lg:pr-14 lg:pb-0"
            >
              <PlatformChart campaigns={campaigns} />
            </div>

            <div className="min-w-0 lg:pl-14">
              <NicheChart creators={creators} />
            </div>
          </div>

          <CampaignPreview campaigns={campaigns} />

          <NegotiationPreview negotiations={negotiations} />
        </>
      )}
    </>
  )
}