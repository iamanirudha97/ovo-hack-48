import { useEffect, useState } from "react"

import { getCreatorById } from "@/api/creators"

export default function useCreatorDetails(creatorId) {
    const [creator, setCreator] = useState(null)
    const [accountId, setAccountId] = useState(null)

    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    useEffect(() => {
        let active = true

        async function loadCreator() {
            try {
                setLoading(true)
                setError(null)

                const data = await getCreatorById(creatorId)

                if (active) {
                    setCreator(data)
                    setAccountId(data.accounts[0]?.account_id ?? null)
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

        loadCreator()

        return () => {
            active = false
        }
    }, [creatorId])

    const account = creator?.accounts.find(
        (item) => item.account_id === accountId
    )

    return {
        creator,
        account,
        accountId,
        setAccountId,
        loading,
        error,
    }
}