import axios from "axios"

const api = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL,
    timeout: 30000,
    headers: {
        Accept: "application/json",
    },
})

export const AI_TIMEOUT = 300000

api.interceptors.response.use(
    (response) => response,

    (error) => {
        if (axios.isCancel(error)) {
            return Promise.reject(error)
        }

        const backendError = error.response?.data?.error

        const requestId =
            error.response?.headers?.["x-request-id"] ?? null

        let message = "Something went wrong."

        if (backendError?.message) {
            message = backendError.message
        } else if (error.code === "ECONNABORTED") {
            message = "The request timed out. Please try again."
        } else if (!error.response) {
            message = "Unable to connect to the server."
        }

        const apiError = new Error(message, { cause: error })

        apiError.status = error.response?.status ?? null
        apiError.code = backendError?.code ?? error.code
        apiError.details = backendError?.details ?? []
        apiError.requestId = requestId

        return Promise.reject(apiError)
    },
)

export default api