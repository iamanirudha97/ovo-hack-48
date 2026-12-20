import { useState } from "react"
import { Search } from "lucide-react"

import { Input } from "@/components/ui/input"
import { formatLabel } from "@/lib/formatters"

const statusColors = {
  active: "bg-blue-500",
  negotiating: "bg-violet-500",
  accepted: "bg-emerald-600",
  stalled: "bg-amber-500",
  rejected: "bg-red-500",
  withdrawn: "bg-neutral-400",
}

export default function ConversationSidebar({
  conversations,
  selectedId,
  selectConversation,
  sending,
}) {
  const [search, setSearch] = useState("")

  const filtered = conversations.filter((item) => {
    const text = [
      item.creator_name,
      item.campaign_name,
      item.brand_name,
    ]
      .join(" ")
      .toLowerCase()

    return text.includes(search.trim().toLowerCase())
  })

  return (
    <aside
      className="flex min-h-0 flex-col border-b
      border-black/20 lg:border-r lg:border-b-0"
    >
      <div className="border-b border-black/15 p-5">
        <div className="mb-5 flex items-center justify-between">
          <h2 className="font-heading text-2xl italic">
            Inbox.
          </h2>

          <span className="eyebrow text-muted-foreground">
            {conversations.length} conversations
          </span>
        </div>

        <div className="relative">
          <Search
            size={16}
            className="absolute left-3 top-1/2
            -translate-y-1/2 text-muted-foreground"
          />

          <Input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search conversations..."
            aria-label="Search conversations"
            className="h-10 rounded-none border-black/20
            bg-transparent pl-10 shadow-none"
          />
        </div>
      </div>

      <div className="max-h-64 flex-1 overflow-y-auto lg:max-h-none">
        {filtered.map((item) => {
          const selected = selectedId === item.conversation_id

          return (
            <button
              key={item.conversation_id}
              onClick={() =>
                selectConversation(item.conversation_id)
              }
              disabled={sending}
              aria-current={selected ? "true" : undefined}
              className={`w-full border-b border-black/10
              border-l-2 p-5 text-left transition-colors ${
                selected
                  ? "border-l-ovo-red bg-black/[0.055]"
                  : "border-l-transparent hover:bg-black/[0.03]"
              }`}
            >
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium">
                  {item.creator_name}
                </span>

                <span className="text-[11px] text-muted-foreground">
                  {new Date(item.updated_at).toLocaleDateString(
                    "en-US",
                    {
                      month: "short",
                      day: "numeric",
                    }
                  )}
                </span>
              </div>

              <p className="mt-1 truncate text-xs text-muted-foreground">
                {item.campaign_name}
              </p>

              <p
                className="mt-3 line-clamp-2 text-sm
                leading-5 text-muted-foreground"
              >
                {item.last_message}
              </p>

              <div className="mt-4 flex items-center gap-2">
                <span
                  className={`size-2 rounded-full ${
                    statusColors[item.status] ?? "bg-neutral-400"
                  }`}
                />

                <span className="text-[10px] uppercase tracking-widest">
                  {formatLabel(item.status)}
                </span>
              </div>
            </button>
          )
        })}

        {filtered.length === 0 && (
          <p className="p-6 text-sm text-muted-foreground">
            No conversations found.
          </p>
        )}
      </div>
    </aside>
  )
}