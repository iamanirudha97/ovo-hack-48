import { Link } from "react-router-dom"

import {
  ArrowUpRight,
  ChevronLeft,
  ChevronRight,
  LoaderCircle,
} from "lucide-react"

import { Button } from "@/components/ui/button"

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

import {
  formatLabel,
  formatNumber,
  formatPercentage,
} from "@/lib/formatters"

const platformColors = {
  instagram: "#9276B7",
  youtube: "#CC7265",
  tiktok: "#5477B4",
}

export default function CreatorTable({
  creators,
  filteredCount,
  filtering,
  filters,
  page,
  setPage,
  totalPages,
  pageSize,
}) {
  const start = filteredCount
    ? (page - 1) * pageSize + 1
    : 0

  const end = Math.min(
    page * pageSize,
    filteredCount
  )

  return (
    <section>
      <div
        className="mb-5 flex items-center justify-between
        border-b border-foreground pb-4"
      >
        <span className="eyebrow">
          Creator directory
        </span>

        <div className="flex items-center gap-3">
          {filtering && (
            <LoaderCircle
              size={15}
              className="animate-spin"
            />
          )}

          <span className="eyebrow text-muted-foreground">
            {filteredCount} results
          </span>
        </div>
      </div>

      <Table>
        <TableHeader>
          <TableRow
            className="border-foreground hover:bg-transparent"
          >
            <TableHead className="eyebrow pl-0">
              Creator
            </TableHead>

            <TableHead className="eyebrow">
              Niches
            </TableHead>

            <TableHead className="eyebrow">
              Content styles
            </TableHead>

            <TableHead className="eyebrow">
              Platform
            </TableHead>

            <TableHead className="eyebrow">
              Followers
            </TableHead>

            <TableHead className="eyebrow">
              Engagement
            </TableHead>

            <TableHead className="w-10">
              <span className="sr-only">
                Open creator profile
              </span>
            </TableHead>
          </TableRow>
        </TableHeader>

        <TableBody>
          {creators.map((creator) => {
            const accounts = creator.accounts.filter(
              (account) =>
                filters.platform === "all" ||
                account.platform === filters.platform
            )

            return (
              <TableRow
                key={creator.creator_id}
                className="group border-border
                transition-colors hover:bg-black/[0.025]"
              >
                <TableCell className="py-5 pl-0">
                  <Link
                    to={`/creators/${creator.creator_id}`}
                    className="text-base font-medium
                    tracking-tight underline-offset-4
                    hover:underline"
                  >
                    {creator.name}
                  </Link>

                  <p
                    className="mt-1 text-xs
                    text-muted-foreground"
                  >
                    {creator.creator_id}
                  </p>
                </TableCell>

                <TableCell>
                  <p className="font-medium">
                    {formatLabel(creator.primary_niche)}
                  </p>

                  {creator.secondary_niches.length > 0 && (
                    <p
                      className="mt-1 max-w-[190px]
                      whitespace-normal text-xs
                      leading-5 text-muted-foreground"
                    >
                      {creator.secondary_niches
                        .map(formatLabel)
                        .join(", ")}
                    </p>
                  )}
                </TableCell>

                <TableCell>
                  <div className="flex max-w-[220px] flex-wrap gap-1.5">
                    {creator.content_styles.map((style) => (
                      <span
                        key={style}
                        className="border border-black/15
                        px-2 py-1 text-[11px]"
                      >
                        {formatLabel(style)}
                      </span>
                    ))}
                  </div>
                </TableCell>

                <TableCell>
                  <div className="space-y-2">
                    {accounts.map((account) => (
                      <div
                        key={account.account_id}
                        className="flex h-5 items-center gap-2"
                      >
                        <span
                          className="size-2 rounded-full"
                          style={{
                            backgroundColor:
                              platformColors[account.platform],
                          }}
                        />

                        <span className="text-sm">
                          {formatLabel(account.platform)}
                        </span>
                      </div>
                    ))}
                  </div>
                </TableCell>

                <TableCell>
                  <div className="space-y-2">
                    {accounts.map((account) => (
                      <p
                        key={account.account_id}
                        className="h-5 text-sm
                        font-medium tabular-nums"
                      >
                        {formatNumber(account.followers)}
                      </p>
                    ))}
                  </div>
                </TableCell>

                <TableCell>
                  <div className="space-y-2">
                    {accounts.map((account) => (
                      <p
                        key={account.account_id}
                        className="h-5 text-sm
                        font-medium tabular-nums"
                      >
                        {formatPercentage(
                          account.engagement_rate
                        )}
                      </p>
                    ))}
                  </div>
                </TableCell>

                <TableCell className="pr-0">
                  <Link
                    to={`/creators/${creator.creator_id}`}
                    aria-label={`View ${creator.name}`}
                    className="flex justify-end"
                  >
                    <ArrowUpRight
                      size={19}
                      className="transition-all
                      group-hover:text-ovo-red
                      group-hover:translate-x-0.5
                      group-hover:-translate-y-0.5"
                    />
                  </Link>
                </TableCell>
              </TableRow>
            )
          })}

          {!filtering && creators.length === 0 && (
            <TableRow className="hover:bg-transparent">
              <TableCell
                colSpan={7}
                className="py-20 text-center"
              >
                <h3 className="section-title">
                  No creators found.
                </h3>

                <p className="mt-3 text-sm text-muted-foreground">
                  Try changing your search or filters.
                </p>
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>

      <div
        className="mt-2 flex flex-wrap items-center
        justify-between gap-5 border-t
        border-foreground py-6"
      >
        <p className="text-sm text-muted-foreground">
          Showing {start}–{end} of {filteredCount} creators
        </p>

        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            size="icon"
            aria-label="Previous page"
            disabled={page === 1 || filtering}
            onClick={() => setPage(page - 1)}
            className="rounded-none border-black/25
            bg-transparent shadow-none"
          >
            <ChevronLeft size={16} />
          </Button>

          <span className="px-2 text-sm tabular-nums">
            {page} / {totalPages}
          </span>

          <Button
            variant="outline"
            size="icon"
            aria-label="Next page"
            disabled={page === totalPages || filtering}
            onClick={() => setPage(page + 1)}
            className="rounded-none border-black/25
            bg-transparent shadow-none"
          >
            <ChevronRight size={16} />
          </Button>
        </div>
      </div>
    </section>
  )
}