import { Link, useParams } from "react-router-dom"
import { ArrowLeft } from "lucide-react"

import CampaignOverview from "@/components/campaigns/CampaignOverview"
import CampaignAudience from "@/components/campaigns/CampaignAudience"
import CreatorRecommendations from "@/components/matching/CreatorRecommendations"

import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"

import useCampaignDetails from "@/hooks/useCampaignDetails"

export default function CampaignDetails() {
  const { campaignId } = useParams()

  return (
    <CampaignContent
      key={campaignId}
      campaignId={campaignId}
    />
  )
}

function CampaignContent({ campaignId }) {
  const {
    campaign,
    brand,
    recommendations,
    topK,
    setTopK,
    loading,
    error,
    assessing,
    assessmentStatus,
    assessmentError,
    generateAssessments,
  } = useCampaignDetails(campaignId)

  return (
    <>
      <div className="pt-8">
        <Link
          to="/campaigns"
          className="eyebrow inline-flex items-center
          gap-2 text-muted-foreground
          transition-colors hover:text-ovo-red"
        >
          <ArrowLeft size={15} />
          All campaigns
        </Link>
      </div>

      {loading && (
        <div className="space-y-8 py-10">
          <Skeleton className="h-20 w-3/4" />
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-72 w-full" />
          <Skeleton className="h-48 w-full" />
        </div>
      )}

      {error && (
        <div className="py-12">
          <p className="mb-5 text-destructive">
            {error.message}
          </p>

          <Button onClick={() => window.location.reload()}>
            Try again
          </Button>
        </div>
      )}

      {!loading && !error && campaign && brand && (
        <>
          <div
            className="mb-8 border-b
            border-foreground py-8"
          >
            <p className="eyebrow mb-4 text-muted-foreground">
              {brand.name} / {campaign.campaign_id}
            </p>

            <h1
              className="font-heading text-4xl
              font-semibold italic leading-tight
              tracking-tight md:text-6xl lg:text-7xl"
            >
              {campaign.campaign_name}
              <span className="text-ovo-red">.</span>
            </h1>
          </div>

          <CampaignOverview
            campaign={campaign}
            brand={brand}
          />

          <CampaignAudience campaign={campaign} />

          <CreatorRecommendations
            campaignId={campaignId}
            recommendations={recommendations}
            topK={topK}
            setTopK={setTopK}
            assessing={assessing}
            assessmentStatus={assessmentStatus}
            assessmentError={assessmentError}
            generateAssessments={generateAssessments}
          />
        </>
      )}
    </>
  )
}