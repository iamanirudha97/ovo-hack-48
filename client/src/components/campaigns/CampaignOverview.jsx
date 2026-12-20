import {
  formatCurrency,
  formatDate,
  formatLabel,
} from "@/lib/formatters"

export default function CampaignOverview({
  campaign,
  brand,
}) {
  const metrics = [
    {
      label: "Brand",
      value: brand.name,
    },
    {
      label: "Platform",
      value: formatLabel(campaign.platform),
    },
    {
      label: "Deliverable",
      value: formatLabel(campaign.deliverable),
    },
    {
      label: "Objective",
      value: formatLabel(campaign.objective),
    },
    {
      label: "Budget / Creator",
      value: formatCurrency(
        campaign.budget_per_creator,
        campaign.currency
      ),
    },
  ]

  return (
    <section>
      <div
        className="grid grid-cols-2 gap-y-7
        border-b border-foreground pb-8
        md:grid-cols-3 xl:grid-cols-5"
      >
        {metrics.map((metric) => (
          <div
            key={metric.label}
            className="pr-5 xl:border-r xl:border-border
            xl:px-6 xl:first:pl-0 xl:last:border-r-0"
          >
            <p className="eyebrow mb-3 text-muted-foreground">
              {metric.label}
            </p>

            <p className="text-lg font-medium tracking-tight">
              {metric.value}
            </p>
          </div>
        ))}
      </div>

      <div
        className="grid gap-10 border-b border-foreground
        py-10 lg:grid-cols-[1.4fr_1fr] lg:gap-0"
      >
        <div className="lg:border-r lg:border-border lg:pr-14">
          <p className="eyebrow mb-4 text-muted-foreground">
            01 / Campaign brief
          </p>

          <h2 className="section-title mb-5">
            {campaign.product_name}
          </h2>

          <p className="max-w-3xl text-sm leading-7">
            {campaign.product_description}
          </p>

          <div className="mt-7">
            <p className="eyebrow mb-3 text-muted-foreground">
              Creative direction
            </p>

            <p className="max-w-3xl text-sm leading-7">
              {campaign.creative_brief}
            </p>
          </div>

          <div className="mt-7">
            <p className="eyebrow mb-3 text-muted-foreground">
              Call to action
            </p>

            <p className="font-heading text-xl italic">
              “{campaign.call_to_action}”
            </p>
          </div>
        </div>

        <div className="lg:pl-14">
          <p className="eyebrow mb-4 text-muted-foreground">
            02 / Campaign parameters
          </p>

          <h2 className="section-title mb-5">
            The details.
          </h2>

          <div className="divide-y divide-border">
            {[
              {
                label: "Category",
                value: formatLabel(brand.category),
              },
              {
                label: "Market segment",
                value: formatLabel(brand.market_segment),
              },
              {
                label: "Product price",
                value: formatCurrency(
                  campaign.product_price,
                  campaign.currency
                ),
              },
              {
                label: "Compensation",
                value: formatLabel(
                  campaign.compensation_model
                ),
              },
              {
                label: "Start date",
                value: formatDate(campaign.start_date),
              },
              {
                label: "End date",
                value: formatDate(campaign.end_date),
              },
            ].map((item) => (
              <div
                key={item.label}
                className="flex items-center
                justify-between gap-5 py-3.5"
              >
                <span className="text-sm text-muted-foreground">
                  {item.label}
                </span>

                <span className="text-right text-sm font-medium">
                  {item.value}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}