# Acme Store — Stripe brownfield demo

<a href="https://www.producthunt.com/products/fetchsandbox?embed=true&utm_source=badge-featured&utm_medium=badge&utm_campaign=badge-fetchsandbox" target="_blank" rel="noopener noreferrer"><img alt="FetchSandbox - Runnable API integrations for developers and AI agents | Product Hunt" width="250" height="54" src="https://api.producthunt.com/widgets/embed-image/v1/featured.svg?post_id=1175731&theme=light"></a>

A small marketing site that sells one product ($49.99) and ships
customers their receipt. Next.js 15 (App Router) on the front,
FastAPI on the back, Clerk for sign-in. **Stripe is intentionally
not wired yet** — that's the demo. A drop-in for FetchSandbox MCP
users to see an agent wire it end-to-end without a real Stripe
account.

## Try it in 5 minutes

1. **Clone the repo:**
   ```bash
   gh repo clone fetchsandbox/brownfield-stripe-demo
   cd brownfield-stripe-demo
   ```

2. **Open in Cursor or Claude Code.** The `.mcp.json` at the root
   wires the FetchSandbox MCP server automatically. No Stripe API
   key. No Stripe account. No signup.

3. **Paste this prompt into your agent chat:**
   ```
   ./fetchsandbox help me wire stripe checkout into this app
   ```

4. **Watch the agent work.** It will:
   - Call FetchSandbox's brain to understand the integration shape
   - Run the curated `accept_payment` workflow against a Stripe sandbox
   - Wire `POST /api/checkout` → Stripe Checkout session
   - Wire `POST /api/stripe-webhook` → mark order paid
   - Add a `/success` page that reads back the session
   - Return a **public receipt URL** as proof the integration works

5. **Verify + commit the diff.** Stage the agent's changes and commit:
   ```bash
   git add . && git commit -m "wire stripe checkout via fetchsandbox"
   ```
   The receipt URL the agent surfaces is a permanent, replayable
   artifact you can paste in PRs, Slack, or share publicly.

> **Variant dispatch prefixes accepted:** `/fetchsandbox`,
> `@fetchsandbox`, `fs:`. Any prefix dispatches to the brain
> deterministically — same routing, same outcome.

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

## What's NOT wired yet (the three gaps the agent fills)

- **Stripe Checkout session creation.** The "Buy now" button needs
  to create a Stripe Checkout Session for $49.99 (USD) and redirect
  the customer to Stripe's hosted page. `POST /api/checkout` is a
  stub that 501s.

- **Stripe webhook handler.** After the customer pays, Stripe fires
  `checkout.session.completed`. We need to receive that, verify the
  signature, look up the order by `client_reference_id`, and mark
  it paid. `POST /api/stripe-webhook` is a stub.

- **Success page.** Stripe redirects back to
  `/success?session_id=...` on completion. We need a page that
  reads the session id and shows "Your order is paid" with the
  receipt URL.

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
After the agent wires Stripe via FetchSandbox, the full
checkout → webhook → success flow works against a sandbox without
ever touching a real Stripe key.

## How it works under the hood

FetchSandbox's MCP server gives the agent:
1. A **brain** — domain knowledge about Stripe (which workflows
   matter, what compliance notes apply, what test cards to use)
2. A **runnable sandbox** — every call against the brain returns
   real-shaped responses (cus_, pi_, evt_ identifiers) backed by
   curated workflows
3. **Receipt URLs** — every workflow run produces a public,
   replayable URL showing the full request/response/webhook trace

The agent uses this to ground its code in real Stripe semantics
without a real Stripe key. You get a working integration AND a
proof artifact your team can replay.

## More demos like this

- [`brownfield-agentmail-demo`](https://github.com/fetchsandbox/brownfield-agentmail-demo) — wire AgentMail inboxes for an AI support agent
- [`brownfield-surge-demo`](https://github.com/fetchsandbox/brownfield-surge-demo) — wire Surge SMS notifications for an orders app

## Learn more

- **FetchSandbox docs:** https://fetchsandbox.com/docs/stripe
- **Install the MCP server:** https://fetchsandbox.com/install
- **FAQ:** https://fetchsandbox.com/faq
