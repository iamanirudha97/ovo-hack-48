import { motion } from "framer-motion"

import { formatCurrency } from "@/lib/formatters"

export default function ChatMessage({
  message,
  creatorName,
  brandName,
  pending = false,
}) {
  const isBrand = message.role === "brand"

  const timestamp = new Date(
    message.timestamp
  ).toLocaleTimeString("en-US", {
    hour: "numeric",
    minute: "2-digit",
  })

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className={`flex ${
        isBrand ? "justify-end" : "justify-start"
      }`}
    >
      <div className="max-w-[90%] md:max-w-[75%]">
        <div
          className={`mb-2 flex items-center gap-3 ${
            isBrand ? "justify-end" : "justify-start"
          }`}
        >
          <span className="text-xs font-medium">
            {isBrand ? `${brandName} (You)` : creatorName}
          </span>

          <span className="text-[10px] text-muted-foreground">
            {timestamp}
          </span>
        </div>

        <div
          className={`px-5 py-4 text-sm leading-6 ${
            isBrand
              ? "bg-black text-white"
              : "border border-black/15 bg-card text-foreground"
          } ${pending ? "opacity-70" : ""}`}
        >
          <p className="whitespace-pre-wrap break-words">
            {message.message}
          </p>

          {message.proposed_rate != null && (
            <div
              className={`mt-4 border-t pt-3 ${
                isBrand ? "border-white/20" : "border-black/15"
              }`}
            >
              <p className="text-[10px] uppercase tracking-widest opacity-70">
                {message.brand_intent === "accept"
                  ? "Confirmed rate"
                  : "Proposed rate"}
              </p>

              <p className="mt-1 text-xl font-medium">
                {formatCurrency(
                  message.proposed_rate,
                  message.currency ?? "USD"
                )}
              </p>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  )
}