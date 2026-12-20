import PageHeader from "@/components/layout/PageHeader"

import CampaignFilters from "@/components/campaigns/CampaignFilters"
import CampaignTable from "@/components/campaigns/CampaignTable"

import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"

import useCampaigns from "@/hooks/useCampaigns"

export default function Campaigns() {
  const {
    campaigns,
    totalCampaigns,
    filteredCount,
    filters,
    options,
    updateFilter,
    resetFilters,
    page,
    setPage,
    totalPages,
    pageSize,
    loading,
    error,
  } = useCampaigns()

  return (
    <>
      <PageHeader title="The campaigns.">
        {!loading && !error && (
          <span className="eyebrow pb-2 text-muted-foreground">
            {totalCampaigns} campaigns
          </span>
        )}
      </PageHeader>

      {loading && (
        <div className="space-y-5">
          <Skeleton className="h-12 w-full" />

          {Array.from({ length: 8 }).map((_, index) => (
            <Skeleton
              key={index}
              className="h-16 w-full"
            />
          ))}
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
          <CampaignFilters
            filters={filters}
            options={options}
            updateFilter={updateFilter}
            resetFilters={resetFilters}
          />

          <CampaignTable
            campaigns={campaigns}
            filteredCount={filteredCount}
            page={page}
            setPage={setPage}
            totalPages={totalPages}
            pageSize={pageSize}
          />
        </>
      )}
    </>
  )
}