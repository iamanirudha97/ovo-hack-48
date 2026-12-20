import api, { AI_TIMEOUT } from "./client"

export async function interpretReply(message) {
    const { data } = await api.post(
        "/replies/interpret",
        {
            message: message.trim(),
        },
        {
            timeout: AI_TIMEOUT,
        }
    )

    return data
}