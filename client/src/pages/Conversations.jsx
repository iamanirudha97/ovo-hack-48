import { Link } from "react-router-dom"

import { ArrowUpRight } from "lucide-react"

import ConversationSidebar from "@/components/chat/ConversationSidebar"
import ChatWindow from "@/components/chat/ChatWindow"

import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"

import useConversations from "@/hooks/useConversations"

export default function Conversations() {
  const {
    conversations,
    conversation,
    selectedId,
    selectConversation,
    loading,
    loadingChat,
    sending,
    pendingMessage,
    error,
    chatError,
    sendError,
    handleSend,
  } = useConversations()

  return (
    <div className="pt-7">
      <div
        className="mb-6 flex flex-wrap items-end
        justify-between gap-4 border-b
        border-foreground pb-5"
      >
        <h1
          className="font-heading text-4xl
          font-semibold italic tracking-tight
          md:text-6xl"
        >
          The conversations.
        </h1>

        <Button asChild className="rounded-none">
          <Link to="/campaigns">
            New negotiation
            <ArrowUpRight size={16} />
          </Link>
        </Button>
      </div>

      {loading && (
        <Skeleton className="h-[65vh] w-full" />
      )}

      {error && (
        <div className="py-10">
          <p className="mb-4 text-destructive">
            {error.message}
          </p>

          <Button onClick={() => window.location.reload()}>
            Try again
          </Button>
        </div>
      )}

      {!loading && !error && (
        <div
          className="grid min-h-[650px]
          grid-rows-[auto_650px]
          border border-black/20
          lg:h-[calc(100dvh-245px)]
          lg:grid-cols-[340px_1fr]
          lg:grid-rows-1"
        >
          <ConversationSidebar
            conversations={conversations}
            selectedId={selectedId}
            selectConversation={selectConversation}
            sending={sending}
          />

          {loadingChat ? (
            <div className="space-y-6 p-8">
              <Skeleton className="h-16 w-2/3" />
              <Skeleton className="ml-auto h-24 w-3/4" />
              <Skeleton className="h-24 w-2/3" />
            </div>
          ) : chatError ? (
            <div className="flex items-center justify-center p-8">
              <p className="text-destructive">
                {chatError.message}
              </p>
            </div>
          ) : conversation &&
            conversation.conversation_id === selectedId ? (
            <ChatWindow
              conversation={conversation}
              pendingMessage={pendingMessage}
              sending={sending}
              sendError={sendError}
              handleSend={handleSend}
            />
          ) : (
            <div
              className="flex flex-col items-center
              justify-center gap-5 p-10 text-center"
            >
              <h2 className="section-title">
                Start a conversation.
              </h2>

              <p className="text-sm text-muted-foreground">
                Choose a campaign and select a recommended
                creator to begin negotiating.
              </p>

              <Button asChild className="rounded-none">
                <Link to="/campaigns">
                  Explore campaigns
                  <ArrowUpRight size={16} />
                </Link>
              </Button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}