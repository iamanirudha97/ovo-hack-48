import { CalendarDays } from "lucide-react"

import {
  formatCurrency,
  formatDate,
  formatLabel,
} from "@/lib/formatters"

export default function CreatorRates({ account }) {
  return (
    <section className="py-10">
      <div
        className="mb-8 flex flex-wrap items-end
        justify-between gap-5"
      >
        <div>
          <p className="eyebrow mb-4 text-muted-foreground">
            04 / Commercial information
          </p>

          <h2 className="section-title">
            The rate card.
          </h2>
        </div>

        <div className="flex items-center gap-2 text-sm">
          <CalendarDays size={16} />

          <span className="text-muted-foreground">
            Available from
          </span>

          <span className="font-medium">
            {formatDate(account.available_from)}
          </span>
        </div>
      </div>

      <div className="border-t border-foreground">
        {account.rate_cards.map((card, index) => (
          <div
            key={card.deliverable}
            className="flex items-center justify-between
            gap-5 border-b border-border py-6"
          >
            <div className="flex items-center gap-7">
              <span
                className="font-heading text-2xl
                italic text-muted-foreground"
              >
                {String(index + 1).padStart(2, "0")}
              </span>

              <div>
                <p className="text-lg font-medium tracking-tight">
                  {formatLabel(card.deliverable)}
                </p>

                <p className="mt-1 text-xs text-muted-foreground">
                  {formatLabel(account.platform)}
                </p>
              </div>
            </div>

            <div className="text-right">
              <p className="text-2xl font-medium tracking-tight">
                {formatCurrency(
                  card.asking_rate,
                  account.currency
                )}
              </p>

              <p className="eyebrow mt-1 text-muted-foreground">
                Asking rate
              </p>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}