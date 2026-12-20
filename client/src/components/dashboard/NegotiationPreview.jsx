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

const statusColors = {
  active: "bg-blue-500",
  negotiating: "bg-violet-500",
  accepted: "bg-emerald-600",
  stalled: "bg-amber-500",
  rejected: "bg-red-500",
  withdrawn: "bg-neutral-400",
}

export default function NegotiationPreview({
  negotiations,
}) {
  const preview = negotiations.slice(0, 5)

  return (
    <section className="py-12">
      <div className="mb-8 flex items-end justify-between gap-4">
        <div>
          <p className="eyebrow mb-3 text-muted-foreground">
            04 / Negotiation activity
          </p>

          <h2 className="section-title">
            The negotiations.
          </h2>
        </div>

        <Link
          to="/conversations"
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
              Creator
            </TableHead>

            <TableHead className="eyebrow">
              Campaign
            </TableHead>

            <TableHead className="eyebrow">
              Platform
            </TableHead>

            <TableHead className="eyebrow">
              Status
            </TableHead>

            <TableHead className="eyebrow">
              Counteroffers
            </TableHead>

            <TableHead className="eyebrow">
              Agreed rate
            </TableHead>

            <TableHead className="w-10">
              <span className="sr-only">
                Open conversation
              </span>
            </TableHead>
          </TableRow>
        </TableHeader>

        <TableBody>
          {preview.map((conversation) => (
            <TableRow
              key={conversation.conversation_id}
              className="group border-border
              transition-colors hover:bg-black/[0.025]"
            >
              <TableCell className="py-5 pl-0 font-medium">
                {conversation.creator_name}
              </TableCell>

              <TableCell className="text-muted-foreground">
                {conversation.campaign_name}
              </TableCell>

              <TableCell>
                {formatLabel(conversation.platform)}
              </TableCell>

              <TableCell>
                <div className="flex items-center gap-2">
                  <span
                    className={`size-2 rounded-full ${
                      statusColors[conversation.status] ??
                      "bg-neutral-400"
                    }`}
                  />

                  {formatLabel(conversation.status)}
                </div>
              </TableCell>

              <TableCell className="tabular-nums">
                {conversation.counteroffer_count}
                {" / "}
                {conversation.max_counteroffers}
              </TableCell>

              <TableCell className="font-medium tabular-nums">
                {formatCurrency(
                  conversation.agreed_rate,
                  conversation.currency
                )}
              </TableCell>

              <TableCell className="pr-0">
                <Link
                  to={`/conversations?conversation=${encodeURIComponent(
                    conversation.conversation_id
                  )}`}
                  aria-label={`Open conversation with ${conversation.creator_name}`}
                  className="flex justify-end"
                >
                  <ArrowUpRight
                    size={18}
                    className="transition-colors
                    group-hover:text-ovo-red"
                  />
                </Link>
              </TableCell>
            </TableRow>
          ))}

          {preview.length === 0 && (
            <TableRow>
              <TableCell
                colSpan={7}
                className="py-12 text-center text-muted-foreground"
              >
                No negotiations yet. Select a campaign
                to start a conversation.
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>
    </section>
  )
}