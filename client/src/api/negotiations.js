import api, { AI_TIMEOUT } from "./client"

export async function startNegotiation(
    campaignId,
    accountId
) {
    const { data } = await api.post(
        "/negotiations",
        {
            campaign_id: campaignId,
            account_id: accountId,
        },
        {
            timeout: AI_TIMEOUT,
        }
    )

    return data
}

export async function getNegotiations(filters = {}) {
    const { data } = await api.get("/negotiations", {
        params: filters,
    })

    return data
}

export async function getNegotiationById(conversationId) {
    const { data } = await api.get(
        `/negotiations/${encodeURIComponent(conversationId)}`
    )

    return data
}

export async function sendMessage(
    conversationId,
    message
) {
    const { data } = await api.post(
        `/negotiations/${encodeURIComponent(conversationId)}/messages`,
        {
            message: message.trim(),
        },
        {
            timeout: AI_TIMEOUT,
        }
    )

    return data
}