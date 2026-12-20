import { useEffect, useState } from "react"

import { getCampaignById } from "@/api/campaigns"
import {
    getRecommendations,
    assessCreators,
} from "@/api/matching"

export default function useCampaignDetails(campaignId) {
    const [campaign, setCampaign] = useState(null)
    const [brand, setBrand] = useState(null)

    const [recommendations, setRecommendations] = useState([])
    const [topK, setTopK] = useState(5)

    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    const [assessing, setAssessing] = useState(false)
    const [assessmentError, setAssessmentError] = useState(null)
    const [assessmentStatus, setAssessmentStatus] =
        useState("not_requested")

    useEffect(() => {
        let active = true

        async function loadCampaign() {
            try {
                setLoading(true)
                setError(null)
                setAssessmentError(null)

                const [details, matches] = await Promise.all([
                    getCampaignById(campaignId),
                    getRecommendations(campaignId, topK),
                ])

                if (active) {
                    setCampaign(details.campaign)
                    setBrand(details.brand)
                    setRecommendations(matches.recommendations)
                    setAssessmentStatus(matches.assessment_status)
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

        loadCampaign()

        return () => {
            active = false
        }
    }, [campaignId, topK])

    async function generateAssessments() {
        if (assessing || loading || !recommendations.length) {
            return
        }

        try {
            setAssessing(true)
            setAssessmentError(null)

            const result = await assessCreators(
                campaignId,
                topK
            )

            setRecommendations(result.recommendations)
            setAssessmentStatus(result.assessment_status)
        } catch (error) {
            setAssessmentError(error)
        } finally {
            setAssessing(false)
        }
    }

    return {
        campaign,
        brand,
        recommendations,
        topK,
        setTopK,
        loading,
        error,
        assessing,
        assessmentError,
        assessmentStatus,
        generateAssessments,
    }
}