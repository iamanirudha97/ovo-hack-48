import api from "./client"

export async function getCreators(filters = {}) {
    const { data } = await api.get("/creators", {
        params: filters,
    })

    return data
}

export async function getCreatorById(creatorId) {
    const { data } = await api.get(
        `/creators/${encodeURIComponent(creatorId)}`
    )

    return data
}