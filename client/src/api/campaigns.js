import api from "./client"

export async function getBrands() {
    const { data } = await api.get("/brands")

    return data
}

export async function getCampaigns(filters = {}) {
    const { data } = await api.get("/campaigns", {
        params: filters,
    })

    return data
}

export async function getCampaignById(campaignId) {
    const { data } = await api.get(
        `/campaigns/${encodeURIComponent(campaignId)}`
    )

    return data
}