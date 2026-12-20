import { useEffect, useState } from "react"

import { getCampaigns, getBrands } from "@/api/campaigns"
import { getCreators } from "@/api/creators"
import { getNegotiations } from "@/api/negotiations"

export default function useDashboard() {
    const [data, setData] = useState({
        campaigns: [],
        creators: [],
        brands: [],
        negotiations: [],
    })

    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    useEffect(() => {
        let active = true

        async function loadDashboard() {
            try {
                const [
                    campaigns,
                    creators,
                    brands,
                    negotiations,
                ] = await Promise.all([
                    getCampaigns(),
                    getCreators(),
                    getBrands(),
                    getNegotiations(),
                ])

                if (active) {
                    setData({
                        campaigns,
                        creators,
                        brands,
                        negotiations,
                    })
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

        loadDashboard()

        return () => {
            active = false
        }
    }, [])

    return {
        ...data,
        loading,
        error,
    }
}