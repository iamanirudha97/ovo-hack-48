import api, { AI_TIMEOUT } from "./client"

export async function getRecommendations(
    campaignId,
    topK = 5
) {
    const { data } = await api.get(
        `/campaigns/${encodeURIComponent(campaignId)}/recommendations`,
        {
            params: {
                top_k: topK,
            },
        }
    )

    return data
}

export async function assessCreators(
    campaignId,
    topK = 5
) {
    const { data } = await api.post(
        `/campaigns/${encodeURIComponent(campaignId)}/assessments`,
        null,
        {
            params: {
                top_k: topK,
            },
            timeout: AI_TIMEOUT,
        }
    )

    return data
}