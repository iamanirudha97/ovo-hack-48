import { Search, RotateCcw } from "lucide-react"

import { Input } from "@/components/ui/input"

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

import { formatLabel } from "@/lib/formatters"

export default function CampaignFilters({
  filters,
  options,
  updateFilter,
  resetFilters,
}) {
  const filterGroups = [
    {
      key: "brand_id",
      label: "All brands",
      items: options.brands.map((brand) => ({
        value: brand.id,
        label: brand.name,
      })),
    },
    {
      key: "platform",
      label: "All platforms",
      items: options.platforms.map((value) => ({
        value,
        label: formatLabel(value),
      })),
    },
    {
      key: "category",
      label: "All categories",
      items: options.categories.map((value) => ({
        value,
        label: formatLabel(value),
      })),
    },
    {
      key: "objective",
      label: "All objectives",
      items: options.objectives.map((value) => ({
        value,
        label: formatLabel(value),
      })),
    },
    {
      key: "negotiation",
      label: "All budgets",
      items: [
        {
          value: "required",
          label: "Negotiation required",
        },
        {
          value: "within_budget",
          label: "Within budget",
        },
      ],
    },
  ]

  return (
    <section className="mb-8 space-y-5">
      <div className="relative">
        <Search
          size={18}
          className="absolute left-4 top-1/2
          -translate-y-1/2 text-muted-foreground"
        />

        <Input
          type="search"
          aria-label="Search campaigns"
          placeholder="Search campaigns, brands or products..."
          value={filters.search}
          onChange={(event) =>
            updateFilter("search", event.target.value)
          }
          className="h-12 rounded-none border-black/25
          bg-transparent pl-12 shadow-none
          focus-visible:ring-1"
        />
      </div>

      <div className="flex flex-wrap items-center gap-3">
        {filterGroups.map((group) => (
          <Select
            key={group.key}
            value={filters[group.key]}
            onValueChange={(value) =>
              updateFilter(group.key, value)
            }
          >
            <SelectTrigger
              aria-label={group.label}
              className="w-full rounded-none border-black/25
              bg-transparent shadow-none
              sm:w-[185px] data-[size=default]:h-10"
            >
              <SelectValue />
            </SelectTrigger>

            <SelectContent className="rounded-none">
              <SelectItem value="all">
                {group.label}
              </SelectItem>

              {group.items.map((item) => (
                <SelectItem
                  key={item.value}
                  value={item.value}
                >
                  {item.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        ))}

        <button
          type="button"
          onClick={resetFilters}
          className="eyebrow flex items-center gap-2
          py-3 text-muted-foreground transition-colors
          hover:text-ovo-red sm:ml-auto"
        >
          <RotateCcw size={14} />
          Reset filters
        </button>
      </div>
    </section>
  )
}