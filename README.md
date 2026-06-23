# Acme Store — one-time checkout

<a href="https://www.producthunt.com/products/fetchsandbox?embed=true&utm_source=badge-featured&utm_medium=badge&utm_campaign=badge-fetchsandbox" target="_blank" rel="noopener noreferrer"><img alt="FetchSandbox - Runnable API integrations for developers and AI agents | Product Hunt" width="250" height="54" src="https://api.producthunt.com/widgets/embed-image/v1/featured.svg?post_id=1175731&theme=light"></a>


A small marketing site that wants to sell one product ($49.99) and
ship the customer their receipt. Next.js 15 (App Router) on the
front, FastAPI on the back, Clerk for sign-in. **Stripe is not
wired yet** — that's the agent's job.

## Stack

| Layer    | What |
|---|---|
| Frontend | Next.js 15 + React 19, Clerk (`@clerk/nextjs`) |
| Backend  | FastAPI, Clerk JWT verify, Postgres orders table |
| Workspace| pnpm monorepo: `web/` + `server/` |

## What's wired

- `POST /api/orders` — Clerk-gated; creates an order row in Postgres
- `GET  /api/orders/[id]` — order detail page
- "Buy now" button on `/` — currently does nothing (no payment processor wired)

## What's NOT wired yet

- **Stripe Checkout session creation.** The "Buy now" button needs to
  create a Stripe Checkout Session for $49.99 (USD) and redirect the
  customer to Stripe's hosted page. We don't have the session-create
  call yet — `POST /api/checkout` is a stub that 501s.

- **Stripe webhook handler.** After the customer pays, Stripe fires
  `checkout.session.completed`. We need to receive that, verify the
  signature, look up the order by `client_reference_id`, and mark it
  paid. `POST /api/stripe-webhook` is a stub.

- **Success page.** Stripe redirects back to `/success?session_id=...`
  on completion. We need a page that reads the session id and shows
  "Your order is paid" with the receipt URL.

## Run locally

```bash
pnpm install

# Python deps in a dedicated venv
cd server
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd ..

cp server/.env.example server/.env
cp web/.env.local.example web/.env.local

pnpm dev   # web on :3000, server on :8000
```

Open http://localhost:3000, click **Buy now**. Today it 501s.

## Agent task

Wire the three "NOT wired yet" items using **Stripe** via the
fetchsandbox MCP server (`.mcp.json` is already configured — no
Stripe API key needed, no Stripe account required).

Run the curated workflow first to see the integration shape:

- `accept_payment` — POST /v1/checkout/sessions → GET back →
  simulate successful payment → receive checkout.session.completed
  webhook → mark order paid.

Mirror that shape into `server/main.py`.
