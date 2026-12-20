import PageHeader from "@/components/layout/PageHeader"

import CreatorFilters from "@/components/creators/CreatorFilters"
import CreatorTable from "@/components/creators/CreatorTable"

import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"

import useCreators from "@/hooks/useCreators"

export default function Creators() {
  const {
    creators,
    totalCreators,
    filteredCount,
    options,
    filters,
    updateFilter,
    resetFilters,
    page,
    setPage,
    totalPages,
    pageSize,
    loading,
    filtering,
    error,
  } = useCreators()

  return (
    <>
      <PageHeader title="The creators.">
        {!loading && (
          <span className="eyebrow pb-2 text-muted-foreground">
            {totalCreators} creators
          </span>
        )}
      </PageHeader>

      {loading && (
        <div className="space-y-5">
          <Skeleton className="h-12 w-full" />

          {Array.from({ length: 8 }).map((_, index) => (
            <Skeleton
              key={index}
              className="h-20 w-full"
            />
          ))}
        </div>
      )}

      {!loading && (
        <>
          <CreatorFilters
            filters={filters}
            options={options}
            updateFilter={updateFilter}
            resetFilters={resetFilters}
          />

          {error ? (
            <div className="py-12">
              <p className="mb-5 text-destructive">
                {error.message}
              </p>

              <Button onClick={() => window.location.reload()}>
                Try again
              </Button>
            </div>
          ) : (
            <CreatorTable
              creators={creators}
              filteredCount={filteredCount}
              filtering={filtering}
              filters={filters}
              page={page}
              setPage={setPage}
              totalPages={totalPages}
              pageSize={pageSize}
            />
          )}
        </>
      )}
    </>
  )
}