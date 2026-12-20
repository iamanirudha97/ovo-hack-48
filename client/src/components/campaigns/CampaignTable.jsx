import { Link } from "react-router-dom"

import {
  ArrowUpRight,
  ChevronLeft,
  ChevronRight,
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
  formatCurrency,
  formatLabel,
  formatDate,
} from "@/lib/formatters"

export default function CampaignTable({
  campaigns,
  filteredCount,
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
          Campaign directory
        </span>

        <span className="eyebrow text-muted-foreground">
          {filteredCount} results
        </span>
      </div>

      <Table>
        <TableHeader>
          <TableRow
            className="border-foreground hover:bg-transparent"
          >
            <TableHead className="eyebrow pl-0">
              Campaign
            </TableHead>

            <TableHead className="eyebrow">
              Brand
            </TableHead>

            <TableHead className="eyebrow">
              Platform
            </TableHead>

            <TableHead className="eyebrow">
              Objective
            </TableHead>

            <TableHead className="eyebrow">
              Budget / Creator
            </TableHead>

            <TableHead className="eyebrow">
              Campaign window
            </TableHead>

            <TableHead className="w-10">
              <span className="sr-only">
                Open campaign
              </span>
            </TableHead>
          </TableRow>
        </TableHeader>

        <TableBody>
          {campaigns.map((campaign) => (
            <TableRow
              key={campaign.campaign_id}
              className="group border-border
              transition-colors hover:bg-black/[0.03]"
            >
              <TableCell className="py-5 pl-0">
                <Link
                  to={`/campaigns/${campaign.campaign_id}`}
                  className="font-medium underline-offset-4
                  hover:underline"
                >
                  {campaign.campaign_name}
                </Link>

                <p className="mt-1 text-xs text-muted-foreground">
                  {campaign.product_name}
                </p>
              </TableCell>

              <TableCell>
                <p>{campaign.brand_name}</p>

                <p className="mt-1 text-xs text-muted-foreground">
                  {formatLabel(campaign.category)}
                </p>
              </TableCell>

              <TableCell>
                <p>{formatLabel(campaign.platform)}</p>

                <p className="mt-1 text-xs text-muted-foreground">
                  {formatLabel(campaign.deliverable)}
                </p>
              </TableCell>

              <TableCell>
                {formatLabel(campaign.objective)}
              </TableCell>

              <TableCell>
                <p className="font-medium tabular-nums">
                  {formatCurrency(
                    campaign.budget_per_creator,
                    campaign.currency
                  )}
                </p>

                {campaign.negotiation_count > 0 && (
                  <div
                    className="mt-1.5 flex items-center gap-1.5
                    text-xs text-amber-700"
                    title="Creators requiring negotiation among the top five recommendations"
                  >
                    <span className="size-1.5 rounded-full bg-amber-500" />

                    {campaign.negotiation_count}
                    {" "}
                    {campaign.negotiation_count === 1
                      ? "creator requires"
                      : "creators require"}
                    {" "}negotiation
                  </div>
                )}
              </TableCell>        

              <TableCell>
                <p>{formatDate(campaign.start_date)}</p>

                <p className="mt-1 text-xs text-muted-foreground">
                  to {formatDate(campaign.end_date)}
                </p>
              </TableCell>

              <TableCell className="pr-0">
                <Link
                  to={`/campaigns/${campaign.campaign_id}`}
                  aria-label={`View ${campaign.campaign_name}`}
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
          ))}

          {campaigns.length === 0 && (
            <TableRow className="hover:bg-transparent">
              <TableCell
                colSpan={7}
                className="py-20 text-center"
              >
                <h3 className="section-title">
                  No campaigns found.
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
          Showing {start}–{end} of {filteredCount} campaigns
        </p>

        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            size="icon"
            aria-label="Previous page"
            disabled={page === 1}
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
            disabled={page === totalPages}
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