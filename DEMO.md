# Stripe checkout demo — Reddit recording brief

A 60–90s screencap showing an agent integrate Stripe checkout into
this brownfield Next.js + FastAPI app, using the FetchSandbox MCP
server, **without burning a real Stripe API key**.

For posting to r/programming, r/aibuilders, r/SideProject, etc.

---

## What the demo is supposed to prove

> An AI agent can wire a real Stripe checkout (session + webhook + success
> page) into an existing codebase in one prompt — happy path proven
> against a real-shape sandbox — without ever touching a Stripe key.

Four beats, exactly:
**1. This is the app (checkout)** → **2. Add Stripe** → **3. Checkout fires** → **4. Webhook received.**

That's the structure the user asked for. Don't add more.

---

## Setup (2 min)

```bash
cd ~/brownfield-stripe-demo
pnpm install
cd server && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd ..
cp server/.env.example server/.env
cp web/.env.local.example web/.env.local
pnpm dev   # web on :3000, server on :8000
```

The `.mcp.json` at repo root is already configured for the
`fetchsandbox` MCP server. No Stripe API key, no Stripe account,
no signup.

---

## The four-beat recording

### Beat 1 — "This is the app" (0–10s)
- Browser at `http://localhost:3000`
- Show: Acme Store landing page, $49.99 product card, **Buy now** button
- Click **Buy now**
- Inline status appears: `Not wired yet (501): not wired — see README…`
- Caption overlay: **"checkout button isn't wired yet"**

### Beat 2 — "Add Stripe" (10–45s)
- Cut to Cursor / Claude Code with the repo open
- Paste **one prompt**:
  ```
  Read README.md, then wire Stripe checkout via the fetchsandbox
  MCP server. Run the accept_payment workflow first to see the shape,
  then implement the three handlers in server/main.py.
  ```
- MCP tool calls appear inline in the agent chat:
  - `mcp__fetchsandbox__list_specs filter="stripe"` → Stripe spec found
  - `mcp__fetchsandbox__list_workflows` → finds `accept_payment` among others
  - `mcp__fetchsandbox__run_workflow workflow_name="accept_payment"` → **steps green**, receipt URL emitted
- Agent writes the `/api/checkout`, `/api/stripe-webhook`, and `/api/checkout/session/{id}` handlers into `server/main.py`
- Caption overlay: **"one prompt. no API key. no signup."**

### Beat 3 — "Checkout fires" (45–70s)
- Cut back to the browser at `http://localhost:3000`
- Click **Buy now** again
- Now: redirect to the sandbox-hosted Stripe-shaped Checkout page
- Submit (test card pre-filled, just click pay)
- Redirect to `/success?session_id=...` — "Your order is paid"
- Caption overlay: **"happy path, end to end"**

### Beat 4 — "Webhook received" (70–90s)
- Cut to the server terminal
- Show: `POST /api/stripe-webhook` log line — `checkout.session.completed` arrived
- Show: order row marked paid with `payment_intent` id
- End frame, hold 3s:
  > **acme store: checkout → stripe → webhook**
  > **one prompt. no API key.**
  > **github.com/fetchsandbox/brownfield-stripe-demo**

---

## Recording guidelines

- **Length:** 60–90s, single take, no audio (caption overlays only). Reddit feeds scroll fast — readable text on mute is what wins.
- **Frame:** browser + IDE + terminal. Three windows. Pre-arrange them once before recording so the cuts are clean.
- **Resolution:** 1920×1080 minimum. Crop to 16:9 for r/programming, 9:16 for r/SideProject (vertical reads more native).

---

## What to post with it on Reddit

### r/programming title
> Wired Stripe checkout into a Next.js app in one prompt. The agent never saw a Stripe API key.

### r/SideProject title
> Took a side-project checkout from "button does nothing" to "real Stripe webhook" in 90 seconds — without a Stripe account

### r/aibuilders title
> Brownfield Next.js + FastAPI. One agent prompt. Stripe checkout + webhook end-to-end, no API key.

### Body (same for all subs)
```
The "Buy now" button on this app was unwired. I gave Cursor (Claude
Code works too) a single prompt: "Read README.md, then wire Stripe
checkout via the fetchsandbox MCP server."

The agent ran the curated Stripe workflow first to see what shape
the API expects (session create → completion → webhook), then wrote
three real handlers into server/main.py. No Stripe API key, no
account, no Postman.

Recording is the full happy path: click Buy Now → 501 → agent wires
it → click again → real Stripe-shape Checkout → webhook fires →
order marked paid.

Repo (clone + try yourself):
github.com/fetchsandbox/brownfield-stripe-demo

Curious what other integrations people would want to see in this
shape. Happy to wire one if there's interest.
```

---

## Known sharp edges

- **Make sure the sandbox base URL is consistent.** The agent will get a `base_url` from `import_spec` — make sure it uses that for both the session-create AND the read-back call, not `api.stripe.com`.
- **Webhook delivery is async** in the sandbox. The agent may need to poll the webhook events endpoint or wait ~1s before showing the "received" state in the terminal cut.
- **Don't show the .env file** on camera. Even though the example has placeholders, Reddit screenshots get scanned by automated leak detectors and you'll get DMs for weeks.

---

## What "good" looks like

- ≤ 90 seconds
- Zero manual code edits — everything written by the agent
- Visible Stripe-shaped Checkout page (real Stripe UX, not generic)
- Webhook log line visible in the terminal at the end
- Final card shows the repo URL
