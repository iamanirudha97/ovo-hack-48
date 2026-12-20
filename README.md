# OVO Hack 48 — AI Creator Partnership Assistant

**Track 2 — Get the Creator's Yes**

An AI-powered creator partnership assistant that helps talent managers
match brand campaigns with suitable creators, evaluate commercial
compatibility, interpret creator replies, and simulate multi-turn
sponsorship negotiations.

Built for OVO Hack 48, December 2026.

## Problem Solved

Talent managers spend considerable time reviewing creator profiles,
comparing audience demographics, evaluating campaign suitability,
checking sponsorship rates and interpreting creator responses.

This application reduces repetitive manual work by automatically
shortlisting eligible creators, explaining their campaign compatibility,
identifying negotiation opportunities and interpreting creator replies.

It helps talent managers make faster, more informed partnership
decisions while maintaining commercial safeguards and giving them
more time to focus on relationship building and closing deals.

## Demo

[![Watch the project demo](https://img.youtube.com/vi/PnZ5caGPLi4/hqdefault.jpg)](https://www.youtube.com/watch?v=PnZ5caGPLi4)

[Watch the full demo on YouTube](https://www.youtube.com/watch?v=PnZ5caGPLi4)

## Quick Start — Docker Compose

Docker Compose is the recommended way to run the application.

### Prerequisites

- Git
- Docker Desktop or Docker Engine with Docker Compose
- A valid Adaption API key with access to the configured models
- Internet connectivity for image builds and AI inference

Python and Node.js do not need to be installed locally when using Docker.

### 1. Clone the repository

```bash
git clone https://github.com/iamanirudha97/ovo-hack-48.git

cd ovo-hack-48
```

### 2. Configure environment variables

Create a local environment file from the provided template.

```bash
cp .env.example .env
```

Open the root `.env` file and replace `YOUR_ACTUAL_API_KEY`
with your Adaption API key.

```env
ADAPTION_API_KEY="YOUR_ACTUAL_API_KEY"

BRAND_INTERPRETATION_MODEL=deepseek-v4.1-flash-1017
CREATOR_NEGOTIATION_MODEL=gemma-4-31b-it
ADAPTION_MODEL=qwen3.5-397b

ADAPTION_TIMEOUT=180
ADAPTION_MAX_RETRIES=1

FRONTEND_PORT=5173
BACKEND_PORT=8000
```

Keep the API key private. The backend receives credentials at runtime.

The frontend does not require an API key.

### 3. Build and start the application

```bash
docker compose up --build
```

Alternatively, run the application in the background.

```bash
docker compose up --build -d
```

The frontend starts after the backend passes its readiness check.

### 4. Access the application

| Service | URL |
|---|---|
| Application | http://localhost:5173 |
| API documentation — Swagger | http://localhost:8000/docs |
| API documentation — ReDoc | http://localhost:8000/redoc |
| Liveness | http://localhost:8000/healthz |
| Readiness | http://localhost:8000/readyz |

## Recommended Demo Workflow

The following workflow demonstrates the main capabilities of the
application using the included synthetic dataset.

### 1. Explore the dashboard

Review the available creators, campaigns, platform distribution
and creator niches.

### 2. Discover a campaign

Open **Campaigns** and select the **Negotiation required** filter.

The current dataset contains 19 campaigns with at least one creator
requiring negotiation among their top five recommendations.

Suggested campaign:

| Property | Value |
|---|---|
| Campaign ID | CMP002 |
| Campaign | AuraVibe Nightfall Recovery |
| Platform | TikTok |
| Deliverable | Video |
| Budget per creator | $700 |
| Suggested creator | Shannon Jones |
| Creator asking rate | $800 |

### 3. Evaluate recommended creators

Open the campaign and explore the ranked recommendations.

Expand a creator to inspect the individual matching components.

| Scoring component | Maximum points |
|---|---:|
| Audience alignment | 35 |
| Content compatibility | 25 |
| Historical performance | 20 |
| Commercial compatibility | 10 |
| Creator growth opportunities | 10 |
| **Total** | **100** |

Select **Generate AI assessments** to receive additional creative
compatibility insights, strengths and limitations.

AI assessments preserve the original algorithmic ranking.

### 4. Start a negotiation

Select **Start Negotiation** for a recommended creator.

You represent the brand. The AI represents the creator and responds
according to the creator's profile, commercial constraints and
conversation history.

Example messages to explore different negotiation scenarios:

**Pricing flexibility**

> Thank you for sharing your rate. Is there any flexibility in your pricing?

**Counteroffer**

> We have discussed this internally and can increase our offer to $750.

**Contractual modification**

> Would you be willing to include an additional video for the same fee?

**Deferral**

> Let me discuss this with my marketing team and get back to you.

**Acceptance**

> We accept your latest proposed rate and the original deliverables.

**Withdrawal**

> Unfortunately, we have decided to proceed with another creator.

Use separate conversations to explore mutually exclusive outcomes.

Responses and negotiation outcomes may vary between runs because
they depend on live model inference.

### 5. Interpret a creator reply

Open **Reply Interpreter** and enter a sample creator response.

> Thanks for reaching out! I would love to collaborate, but my rate
> for this deliverable is $2,500 USD.

Expected classification:

```json
{
  "intent": "counteroffer",
  "proposed_rate": "2500",
  "currency": "USD"
}
```

The interpreter supports four primary intents:

- Acceptance
- Rejection
- Counteroffer
- Question


## Overview

Selecting creators based exclusively on follower counts or content
categories overlooks audience compatibility, historical performance,
commercial feasibility, and opportunities for creators to expand into
new categories.

This application combines deterministic recommendation algorithms
with LLM-powered assessments and negotiation workflows to support
creator partnership decisions.

The application uses synthetic data and simulated conversations.
It does not contact real creators or brands.

## Features

| Feature | Description |
|---|---|
| Dashboard | Explore creator, campaign, platform and negotiation statistics |
| Campaign directory | Search and filter campaigns by brand, platform, category, objective and negotiation availability |
| Creator discovery | Explore creator profiles, audience demographics, historical performance and sponsorship rates |
| Creator matching | Rank eligible creators using weighted compatibility scores |
| AI assessments | Generate evidence-based explanations, strengths and limitations for recommended creators |
| Negotiation assistant | Simulate multi-turn sponsorship negotiations with AI-represented creators |
| Conversation management | Review, pause and resume negotiations |
| Reply interpreter | Classify creator replies and extract proposed compensation and currency |


## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite |
| Styling and components | Tailwind CSS, shadcn/ui, Radix UI |
| Visualization | Recharts |
| HTTP client | Axios |
| Backend | Python 3.11, FastAPI, Uvicorn |
| Data validation | Pydantic |
| Synthetic data generation | NumPy, Faker, Adaption |
| AI inference | Adaption SDK |
| Testing | pytest, FastAPI TestClient |
| Dependency management | uv, npm |
| Containerization | Docker, Docker Compose, Nginx |

## System Architecture

```mermaid
flowchart TD
    A[Browser] --> B[Nginx]
    B --> C[React Application]
    B -->|API requests| D[FastAPI]

    D --> E[Creator Matching Engine]
    D --> F[Negotiation Engine]
    D --> G[Reply Interpreter]

    E --> H[Synthetic Dataset]
    E --> I[AI Assessments]

    F --> J[Commercial Guardrails]
    F --> K[Conversation Persistence]
    F --> L[Brand Message Interpretation]

    I --> M[Adaption API]
    L --> M
    F --> M
    G --> M
```

## AI Model Configuration

Different models are assigned to different inference tasks based
on development evaluations of accuracy, latency and structured
output reliability.

| Task | Model |
|---|---|
| Creator compatibility assessments | `qwen3.5-397b` |
| Standalone creator reply interpretation | `qwen3.5-397b` |
| Brand message interpretation | `deepseek-v4.1-flash-1017` |
| Creator negotiation | `gemma-4-31b-it` |

Creator eligibility, numerical matching scores, recommendation
ranking and commercial guardrails are implemented in Python.

Live AI requests are used for assessments, reply interpretation
and negotiation.

## Included Dataset

The repository includes a pre-generated synthetic dataset.
No data generation is required to run the application.

| Dataset | Records |
|---|---:|
| Creators | 150 |
| Platform accounts | 300 |
| Sponsorship rate cards | 698 |
| Audience profiles | 300 |
| Audience segments | 9,000 |
| Historical performance records | 3,600 |
| Brands | 30 |
| Campaigns | 60 |
| Synthetic evaluation replies | 240 |

The dataset contains synthetic creator profiles, commercial rates,
audience distributions, campaign briefs and historical performance
across Instagram, YouTube and TikTok.

The application uses JSON datasets and in-memory lookup indexes.
No external database setup is required.

## Running Locally Without Docker

### Backend

Prerequisites:

- Python 3.11
- uv

From the repository root, configure the root `.env` file as
described in the Quick Start section.

Install dependencies:

```bash
uv sync --locked
```

Start FastAPI:

```bash
uv run uvicorn ovo_hack_48.api.main:app --reload
```

The backend runs at http://localhost:8000.

### Frontend

Prerequisites:

- Node.js 22.12 or newer in the Node.js 22 release line
- npm

Open a separate terminal.

```bash
cd client

npm ci

cp .env.example .env
```

Ensure `client/.env` contains:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Start the development server:

```bash
npm run dev
```

Open http://localhost:5173.

## Running Automated Tests

From the repository root, with the backend development dependencies
installed and environment configured:

```bash
uv run pytest
```

For compact output:

```bash
uv run pytest -q --tb=short
```

The automated test suite covers:

- Application health and readiness
- Campaign and brand retrieval
- Creator discovery and commercial privacy
- Recommendation ranking and determinism
- AI assessment validation and fallback
- Multi-turn negotiation and conversation persistence
- Commercial guardrails and terminal state protection
- Creator reply interpretation
- Request logging and error handling

The test suite mocks external LLM inference.

Latest local verification: **62 tests passed**.

Additional model evaluation scripts, datasets and historical
benchmark results are available in [`evals/`](evals/).

## Docker Operations

### Check container status

```bash
docker compose ps
```

### View backend logs

```bash
docker compose logs -f backend
```

### View frontend logs

```bash
docker compose logs -f frontend
```

### Stop containers while retaining conversation history

```bash
docker compose stop
```

### Restart stopped containers

```bash
docker compose start
```

### Reset the application

```bash
docker compose down
docker compose up -d
```

Conversation history is stored inside the backend container.

The Docker configuration intentionally uses no bind mounts or
persistent volumes. Removing or recreating the backend container
clears its conversation history.

The original repository datasets remain unchanged during
containerized application usage.

## Troubleshooting

### Port already allocated

Change the host ports in the root `.env` file.

```env
FRONTEND_PORT=5174
BACKEND_PORT=8001
```

Alternatively, override them when starting Docker Compose.

```bash
FRONTEND_PORT=5174 BACKEND_PORT=8001 docker compose up --build
```

The Nginx reverse proxy handles communication with the backend
through Docker's internal network.

### AI requests are failing

- Verify that `ADAPTION_API_KEY` contains a valid credential.
- Confirm access to the configured models.
- Check available inference credits and rate limits.
- Inspect backend logs for validation or connectivity errors.

After changing backend environment variables, run:

```bash
docker compose up -d
```

This may recreate the backend container and clear conversation history.

### AI assessment is unavailable

If assessment output fails validation after the configured retry,
the matching engine can return its original deterministic
recommendations without AI-generated explanations.

### Negotiation response fails validation

The negotiation engine validates generated responses against
commercial and structural constraints before saving them.

If the response cannot be validated after retrying, the application
returns an error and preserves the previously saved conversation.
Review the conversation history before resending a message.

## Repository Structure

```text
ovo-hack-48/
├── client/                     # React frontend
│   ├── src/
│   │   ├── api/                # Axios API clients
│   │   ├── components/         # UI and feature components
│   │   ├── hooks/              # State and data fetching
│   │   ├── lib/                # Formatting and utilities
│   │   └── pages/              # Application pages
│   ├── Dockerfile
│   └── nginx.conf
├── src/ovo_hack_48/
│   ├── api/                    # FastAPI application and routes
│   ├── generation/             # Synthetic data pipeline
│   ├── matching/               # Eligibility, scoring and assessment
│   ├── negotiation/            # Negotiation engine and guardrails
│   ├── prompts/                # LLM prompt templates
│   ├── config.py               # Environment configuration
│   ├── llm.py                  # Shared inference client
│   └── reply_interpreter.py    # Creator reply classification
├── data/                       # Finalized synthetic datasets
├── evals/                      # Evaluation scripts and results
├── tests/                      # Automated test suite
├── .env.example
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── uv.lock
└── README.md
```

## Scope and Limitations

- All creator, brand and campaign data is synthetic.
- Negotiations are simulations and do not create real agreements.
- Live AI functionality depends on external model availability,
  inference latency and API credits.
- The application is designed for local demonstration and does
  not include production authentication or multi-tenant isolation.
- Synthetic commercial thresholds are visible in the repository's
  source datasets. Public-facing API responses exclude confidential
  creator pricing parameters.
- Conversation persistence is local to the current backend environment.

## Technical Documentation

For detailed information about synthetic data generation,
matching algorithms, AI model evaluations, negotiation state
transitions, engineering challenges and architectural decisions,
see the [Technical Engineering Report](docs/TECHNICAL_REPORT.md).

## License

See [LICENSE](LICENSE) for licensing information.
