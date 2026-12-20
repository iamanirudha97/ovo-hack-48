import { useEffect, useRef } from "react"

import { AlertCircle } from "lucide-react"

import ChatMessage from "./ChatMessage"
import ChatComposer from "./ChatComposer"

import {
  formatCurrency,
  formatLabel,
} from "@/lib/formatters"

export default function ChatWindow({
  conversation,
  pendingMessage,
  sending,
  sendError,
  handleSend,
}) {
  const messagesRef = useRef(null)

  useEffect(() => {
    const container = messagesRef.current

    if (container) {
      container.scrollTop = container.scrollHeight
    }
  }, [
    conversation.conversation_id,
    conversation.messages.length,
    sending,
  ])

  return (
    <section className="flex min-h-0 min-w-0 flex-col">
      {/* Conversation header */}
      <div className="border-b border-black/15 p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="font-heading text-3xl italic">
              {conversation.creator_name}
            </h2>

            <p className="mt-1 text-xs text-muted-foreground">
              {conversation.campaign_name}
              {" · "}
              {formatLabel(conversation.platform)}
            </p>
          </div>

          <div className="flex flex-wrap gap-7">
            <div>
              <p className="eyebrow text-muted-foreground">
                Status
              </p>

              <p className="mt-1 text-sm font-medium">
                {formatLabel(conversation.status)}
              </p>
            </div>

            <div>
              <p className="eyebrow text-muted-foreground">
                Counteroffers
              </p>

              <p className="mt-1 text-sm font-medium">
                {conversation.counteroffer_count}
                {" / "}
                {conversation.max_counteroffers}
              </p>
            </div>

            {conversation.agreed_rate != null && (
              <div>
                <p className="eyebrow text-muted-foreground">
                  Agreed rate
                </p>

                <p className="mt-1 text-sm font-medium text-emerald-700">
                  {formatCurrency(
                    conversation.agreed_rate,
                    conversation.currency
                  )}
                </p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Contractual safeguards */}
      {conversation.pending_terms?.length > 0 && (
        <div className="border-b border-amber-300 bg-amber-50 p-4">
          <div className="flex items-center gap-2 text-amber-900">
            <AlertCircle size={16} />

            <span className="text-sm font-medium">
              Contractual review required
            </span>
          </div>

          <ul className="mt-2 list-inside list-disc text-sm text-amber-800">
            {conversation.pending_terms.map((term) => (
              <li key={term}>{term}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Message history */}
      <div
        ref={messagesRef}
        className="min-h-0 flex-1 space-y-7
        overflow-y-auto px-5 py-7 md:px-8"
      >
        {conversation.messages.map((message, index) => (
          <ChatMessage
            key={`${message.timestamp}-${index}`}
            message={message}
            creatorName={conversation.creator_name}
            brandName={conversation.brand_name}
          />
        ))}

        {pendingMessage && (
          <ChatMessage
            message={pendingMessage}
            creatorName={conversation.creator_name}
            brandName={conversation.brand_name}
            pending
          />
        )}

        {sending && (
          <div role="status" className="flex items-center gap-3">
            <div className="flex gap-1">
              {[0, 1, 2].map((item) => (
                <span
                  key={item}
                  className="size-1.5 animate-bounce
                  rounded-full bg-muted-foreground"
                  style={{
                    animationDelay: `${item * 150}ms`,
                  }}
                />
              ))}
            </div>

            <span className="text-xs text-muted-foreground">
              Processing your message...
            </span>
          </div>
        )}
      </div>

      {/* Message input */}
      <ChatComposer
        key={conversation.conversation_id}
        conversation={conversation}
        sending={sending}
        handleSend={handleSend}
        sendError={sendError}
      />
    </section>
  )
}