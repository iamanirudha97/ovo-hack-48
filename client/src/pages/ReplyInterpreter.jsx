
import { useState } from "react"
import { LoaderCircle, Sparkles } from "lucide-react"

import { interpretReply } from "@/api/replies"
import { Button } from "@/components/ui/button"

export default function ReplyInterpreter() {
  const [message, setMessage] = useState("")
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleInterpret(event) {
    event.preventDefault()

    if (!message.trim() || loading) return

    try {
      setLoading(true)
      setError(null)
      setResult(null)

      const data = await interpretReply(message)
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="py-10">
      <p className="eyebrow mb-4 text-muted-foreground">
        AI / Reply analysis
      </p>

      <h1 className="section-title mb-4">
        Reply interpreter.
      </h1>

      <p className="mb-8 max-w-2xl text-sm text-muted-foreground">
        Analyze a creator's response to identify negotiation
        intent, proposed compensation, and reasoning.
      </p>

      <form onSubmit={handleInterpret}>
        <label
          htmlFor="reply-message"
          className="eyebrow mb-3 block"
        >
          Creator response
        </label>

        <textarea
          id="reply-message"
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Paste a creator's reply here..."
          rows={7}
          className="w-full resize-y rounded-none border
          border-foreground/25 bg-transparent p-4 text-sm
          outline-none focus:border-foreground"
        />

        <Button
          type="submit"
          disabled={!message.trim() || loading}
          className="mt-5 h-10 rounded-none px-6
          text-[11px] uppercase tracking-widest"
        >
          {loading ? (
            <>
              <LoaderCircle
                size={15}
                className="animate-spin"
              />
              Analyzing...
            </>
          ) : (
            <>
              <Sparkles size={15} />
              Interpret reply
            </>
          )}
        </Button>
      </form>

      {error && (
        <p role="alert" className="mt-6 text-sm text-destructive">
          {error}
        </p>
      )}

      {result && (
        <div className="mt-10 border-t border-foreground pt-6">
          <p className="eyebrow mb-6 text-muted-foreground">
            Analysis result
          </p>

          <div className="grid gap-6 sm:grid-cols-3">
            <div>
              <p className="eyebrow mb-2 text-muted-foreground">
                Intent
              </p>
              <p className="text-xl font-medium">
                {result.intent}
              </p>
            </div>

            <div>
              <p className="eyebrow mb-2 text-muted-foreground">
                Proposed rate
              </p>
              <p className="text-xl font-medium tabular-nums">
                {result.proposed_rate == null
                  ? "Not specified"
                  : result.proposed_rate.toLocaleString()}
              </p>
            </div>

            <div>
              <p className="eyebrow mb-2 text-muted-foreground">
                Currency
              </p>
              <p className="text-xl font-medium">
                {result.currency || "Not specified"}
              </p>
            </div>
          </div>

          <div className="mt-8 border-t border-border pt-6">
            <p className="eyebrow mb-3 text-muted-foreground">
              AI reasoning
            </p>
            <p className="max-w-3xl text-sm leading-7">
              {result.reasoning || "No reasoning provided."}
            </p>
          </div>
        </div>
      )}
    </section>
  )
}
