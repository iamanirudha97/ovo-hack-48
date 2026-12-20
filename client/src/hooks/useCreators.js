import { useEffect, useMemo, useState } from "react"

import { getCreators } from "@/api/creators"

const PAGE_SIZE = 10

const initialFilters = {
    search: "",
    niche: "all",
    platform: "all",
    content_style: "all",
}

export default function useCreators() {
    const [allCreators, setAllCreators] = useState([])
    const [results, setResults] = useState([])

    const [filters, setFilters] = useState(initialFilters)
    const [page, setPage] = useState(1)

    const [loading, setLoading] = useState(true)
    const [filtering, setFiltering] = useState(false)
    const [error, setError] = useState(null)

    useEffect(() => {
        let active = true

        async function loadCreators() {
            try {
                const data = await getCreators()

                if (active) {
                    setAllCreators(data)
                    setResults(data)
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

        loadCreators()

        return () => {
            active = false
        }
    }, [])

    useEffect(() => {
        if (loading || !allCreators.length) return

        let active = true

        const params = {}

        if (filters.search.trim()) {
            params.search = filters.search.trim()
        }

        if (filters.niche !== "all") {
            params.niche = filters.niche
        }

        if (filters.platform !== "all") {
            params.platform = filters.platform
        }

        if (filters.content_style !== "all") {
            params.content_style = filters.content_style
        }

        const timer = setTimeout(async () => {
            if (Object.keys(params).length === 0) {
                setResults(allCreators)
                setFiltering(false)
                setError(null)
                return
            }

            try {
                setFiltering(true)
                setError(null)

                const data = await getCreators(params)

                if (active) {
                    setResults(data)
                }
            } catch (error) {
                if (active) {
                    setError(error)
                }
            } finally {
                if (active) {
                    setFiltering(false)
                }
            }
        }, 300)

        return () => {
            active = false
            clearTimeout(timer)
        }
    }, [filters, allCreators, loading])

    const options = useMemo(() => {
        const niches = new Set()
        const platforms = new Set()
        const contentStyles = new Set()

        allCreators.forEach((creator) => {
            niches.add(creator.primary_niche)

            creator.secondary_niches.forEach((niche) => {
                niches.add(niche)
            })

            creator.content_styles.forEach((style) => {
                contentStyles.add(style)
            })

            creator.accounts.forEach((account) => {
                platforms.add(account.platform)
            })
        })

        return {
            niches: [...niches].sort(),
            platforms: [...platforms].sort(),
            contentStyles: [...contentStyles].sort(),
        }
    }, [allCreators])

    const totalPages = Math.max(
        1,
        Math.ceil(results.length / PAGE_SIZE)
    )

    const startIndex = (page - 1) * PAGE_SIZE

    const creators = results.slice(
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
        creators,
        totalCreators: allCreators.length,
        filteredCount: results.length,
        options,
        filters,
        updateFilter,
        resetFilters,
        page,
        setPage,
        totalPages,
        pageSize: PAGE_SIZE,
        loading,
        filtering,
        error,
    }
}