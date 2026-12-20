import { BrowserRouter, Routes, Route } from "react-router-dom"

import AppLayout from "@/components/layout/AppLayout"
import PageHeader from "@/components/layout/PageHeader"

import Dashboard from "@/pages/Dashboard"
import Campaigns from "@/pages/Campaigns"
import CampaignDetails from "@/pages/CampaignDetails"
import Creators from "@/pages/Creators"
import CreatorDetails from "@/pages/CreatorDetails"
import Conversations from "@/pages/Conversations"
import ReplyInterpreter from "@/pages/ReplyInterpreter"

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<Dashboard />} />

          <Route
            path="/campaigns"
            element={<Campaigns />}
          />

          <Route
            path="/campaigns/:campaignId"
            element={<CampaignDetails />}
          />

          <Route
            path="/creators"
            element={<Creators />}
          />

          <Route
            path="/creators/:creatorId"
            element={<CreatorDetails />}
          />

          <Route
            path="/conversations"
            element={<Conversations />}
          />

          <Route
            path="/reply-interpreter"
            element={<ReplyInterpreter />}
          />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App