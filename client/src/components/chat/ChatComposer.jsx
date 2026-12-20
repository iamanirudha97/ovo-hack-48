import { useState } from "react"

import {
  ArrowUp,
  LoaderCircle,
  Lock,
} from "lucide-react"

import { Textarea } from "@/components/ui/textarea"
import { Button } from "@/components/ui/button"

import {
  formatCurrency,
  formatLabel,
} from "@/lib/formatters"

export default function ChatComposer({
  conversation,
  sending,
  handleSend,
  sendError,
}) {
  const [message, setMessage] = useState("")

  async function submitMessage() {
    if (!message.trim() || sending) return

    const success = await handleSend(message)

    if (success) {
      setMessage("")
    }
  }

  function handleKeyDown(event) {
    if (
      event.key === "Enter" &&
      !event.shiftKey &&
      !event.nativeEvent.isComposing
    ) {
      event.preventDefault()
      submitMessage()
    }
  }

  if (conversation.is_terminal) {
    return (
      <div className="border-t border-black/20 p-6 text-center">
        <div className="flex items-center justify-center gap-2">
          <Lock size={15} />

          <span className="eyebrow">
            Negotiation {formatLabel(conversation.status)}
          </span>
        </div>

        {conversation.agreed_rate != null && (
          <p className="mt-3 font-heading text-3xl italic">
            Agreed at{" "}
            {formatCurrency(
              conversation.agreed_rate,
              conversation.currency
            )}
          </p>
        )}
      </div>
    )
  }

  return (
    <div className="border-t border-black/20 p-5">
      {conversation.status === "stalled" && (
        <p className="mb-3 text-sm text-amber-800">
          Negotiation paused. Send a message to resume.
        </p>
      )}

      {sendError && (
        <p role="alert" className="mb-3 text-sm text-destructive">
          {sendError.message}
          {" "}Check the conversation before resending.
        </p>
      )}

      <div className="flex items-end gap-3">
        <Textarea
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          onKeyDown={handleKeyDown}
          disabled={sending}
          maxLength={5000}
          rows={2}
          aria-label="Brand message"
          placeholder={`Message ${conversation.creator_name}...`}
          className="max-h-40 min-h-14 resize-none
          rounded-none border-black/25 bg-transparent
          px-4 py-4 shadow-none"
        />

        <Button
          type="button"
          onClick={submitMessage}
          disabled={sending || !message.trim()}
          aria-label="Send message"
          className="size-14 shrink-0 rounded-none"
        >
          {sending ? (
            <LoaderCircle className="animate-spin" />
          ) : (
            <ArrowUp size={20} />
          )}
        </Button>
      </div>

      <div
        className="mt-3 flex justify-between
        text-[11px] text-muted-foreground"
      >
        <span>Enter to send · Shift + Enter for a new line</span>

        <span>{message.length} / 5000</span>
      </div>
    </div>
  )
}