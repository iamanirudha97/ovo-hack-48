import { useEffect, useState } from "react"
import { useSearchParams } from "react-router-dom"

import {
    getNegotiations,
    getNegotiationById,
    sendMessage,
} from "@/api/negotiations"

export default function useConversations() {
    const [searchParams, setSearchParams] = useSearchParams()

    const conversationId = searchParams.get("conversation")

    const [conversations, setConversations] = useState([])
    const [conversation, setConversation] = useState(null)

    const [loading, setLoading] = useState(true)
    const [loadingChat, setLoadingChat] = useState(false)
    const [sending, setSending] = useState(false)

    const [error, setError] = useState(null)
    const [chatError, setChatError] = useState(null)
    const [sendError, setSendError] = useState(null)

    const [pendingMessage, setPendingMessage] = useState(null)

    useEffect(() => {
        let active = true

        async function loadConversations() {
            try {
                const data = await getNegotiations()

                if (active) {
                    setConversations(data)
                }
            } catch (error) {
                if (active) {
                    setError(error)
                }
            } finally {
                if (active) {
                    setLoading(false)
                }
            }
        }

        loadConversations()

        return () => {
            active = false
        }
    }, [])

    const selectedId =
        conversationId ?? conversations[0]?.conversation_id

    useEffect(() => {
        if (!selectedId) return

        let active = true

        async function loadConversation() {
            try {
                setLoadingChat(true)
                setChatError(null)
                setSendError(null)

                const data = await getNegotiationById(selectedId)

                if (active) {
                    setConversation(data)
                }
            } catch (error) {
                if (active) {
                    setChatError(error)
                    setConversation(null)
                }
            } finally {
                if (active) {
                    setLoadingChat(false)
                }
            }
        }

        loadConversation()

        return () => {
            active = false
        }
    }, [selectedId])

    function selectConversation(id) {
        if (sending) return

        setSearchParams({
            conversation: id,
        })
    }

    async function handleSend(message) {
        const text = message.trim()

        if (
            !text ||
            text.length > 5000 ||
            sending ||
            !conversation ||
            conversation.is_terminal ||
            conversation.conversation_id !== selectedId
        ) {
            return false
        }

        const id = conversation.conversation_id

        try {
            setSending(true)
            setSendError(null)

            setPendingMessage({
                role: "brand",
                message: text,
                timestamp: new Date().toISOString(),
            })

            const updated = await sendMessage(id, text)

            setConversation((current) =>
                current?.conversation_id === id
                    ? updated
                    : current
            )

            setConversations((previous) => [
                updated,
                ...previous.filter(
                    (item) => item.conversation_id !== id
                ),
            ])

            return true
        } catch (error) {
            setSendError(error)

            return false
        } finally {
            setSending(false)
            setPendingMessage(null)
        }
    }

    return {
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
    }
}