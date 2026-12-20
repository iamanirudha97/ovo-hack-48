import { Link } from "react-router-dom"
import { ArrowUpRight } from "lucide-react"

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
} from "@/lib/formatters"

export default function CampaignPreview({ campaigns }) {
  const preview = campaigns.slice(0, 5)

  return (
    <section className="border-b border-foreground py-12">
      <div className="mb-8 flex items-end justify-between gap-4">
        <div>
          <p className="eyebrow mb-3 text-muted-foreground">
            03 / Campaign directory
          </p>

          <h2 className="section-title">
            The campaigns.
          </h2>
        </div>

        <Link
          to="/campaigns"
          className="eyebrow flex items-center gap-2
          transition-colors hover:text-ovo-red"
        >
          View all
          <ArrowUpRight size={15} />
        </Link>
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
              Deliverable
            </TableHead>

            <TableHead className="eyebrow">
              Budget / Creator
            </TableHead>

            <TableHead className="w-10">
              <span className="sr-only">Open campaign</span>
            </TableHead>
          </TableRow>
        </TableHeader>

        <TableBody>
          {preview.map((campaign) => (
            <TableRow
              key={campaign.campaign_id}
              className="group border-border
              transition-colors hover:bg-black/[0.025]"
            >
              <TableCell className="py-5 pl-0">
                <Link
                  to={`/campaigns/${campaign.campaign_id}`}
                  className="font-medium hover:underline
                  underline-offset-4"
                >
                  {campaign.campaign_name}
                </Link>
              </TableCell>

              <TableCell className="text-muted-foreground">
                {campaign.brand_name}
              </TableCell>

              <TableCell>
                {formatLabel(campaign.platform)}
              </TableCell>

              <TableCell>
                {formatLabel(campaign.deliverable)}
              </TableCell>

              <TableCell className="font-medium tabular-nums">
                {formatCurrency(
                  campaign.budget_per_creator,
                  campaign.currency
                )}
              </TableCell>

              <TableCell className="pr-0">
                <Link
                  to={`/campaigns/${campaign.campaign_id}`}
                  aria-label={`Open ${campaign.campaign_name}`}
                  className="flex justify-end"
                >
                  <ArrowUpRight
                    size={18}
                    className="transition-all
                    group-hover:text-ovo-red
                    group-hover:translate-x-0.5
                    group-hover:-translate-y-0.5"
                  />
                </Link>
              </TableCell>
            </TableRow>
          ))}

          {preview.length === 0 && (
            <TableRow>
              <TableCell
                colSpan={6}
                className="py-12 text-center text-muted-foreground"
              >
                No campaigns available.
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>
    </section>
  )
}