import { useEffect, useMemo, useState } from "react"

import { getCampaigns } from "@/api/campaigns"

const PAGE_SIZE = 10

const initialFilters = {
    search: "",
    brand_id: "all",
    platform: "all",
    category: "all",
    objective: "all",
    negotiation: "all",
}

export default function useCampaigns() {
    const [campaigns, setCampaigns] = useState([])
    const [filters, setFilters] = useState(initialFilters)
    const [page, setPage] = useState(1)

    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    useEffect(() => {
        let active = true

        async function loadCampaigns() {
            try {
                const data = await getCampaigns()

                if (active) {
                    setCampaigns(data)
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

        loadCampaigns()

        return () => {
            active = false
        }
    }, [])

    const options = useMemo(() => {
        const brands = new Map()

        campaigns.forEach((campaign) => {
            brands.set(
                campaign.brand_id,
                campaign.brand_name
            )
        })

        function uniqueValues(key) {
            return [
                ...new Set(
                    campaigns.map((campaign) => campaign[key])
                ),
            ].sort()
        }

        return {
            brands: Array.from(brands.entries())
                .map(([id, name]) => ({ id, name }))
                .sort((a, b) => a.name.localeCompare(b.name)),

            platforms: uniqueValues("platform"),
            categories: uniqueValues("category"),
            objectives: uniqueValues("objective"),
        }
    }, [campaigns])

    const filteredCampaigns = useMemo(() => {
        const query = filters.search.trim().toLowerCase()

        return campaigns.filter((campaign) => {
            const searchable = [
                campaign.campaign_name,
                campaign.brand_name,
                campaign.product_name,
            ]
                .join(" ")
                .toLowerCase()

            return (
                searchable.includes(query) &&
                (filters.brand_id === "all" ||
                    campaign.brand_id === filters.brand_id) &&
                (filters.platform === "all" ||
                    campaign.platform === filters.platform) &&
                (filters.category === "all" ||
                    campaign.category === filters.category) &&
                (filters.objective === "all" ||
                    campaign.objective === filters.objective) &&
                (filters.negotiation === "all" ||
                    (filters.negotiation === "required" &&
                        campaign.negotiation_count > 0) ||
                    (filters.negotiation === "within_budget" &&
                        campaign.negotiation_count === 0))
            )
        })
    }, [campaigns, filters])

    const totalPages = Math.max(
        1,
        Math.ceil(filteredCampaigns.length / PAGE_SIZE)
    )

    const startIndex = (page - 1) * PAGE_SIZE

    const paginatedCampaigns = filteredCampaigns.slice(
        startIndex,
        startIndex + PAGE_SIZE
    )

    function updateFilter(key, value) {
        setFilters((previous) => ({
            ...previous,
            [key]: value,
        }))

        setPage(1)
    }

    function resetFilters() {
        setFilters(initialFilters)
        setPage(1)
    }

    return {
        campaigns: paginatedCampaigns,
        totalCampaigns: campaigns.length,
        filteredCount: filteredCampaigns.length,
        filters,
        options,
        updateFilter,
        resetFilters,
        page,
        setPage,
        totalPages,
        pageSize: PAGE_SIZE,
        loading,
        error,
    }
}