import os
import httpx
import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

# ── Wired today: Clerk auth + Postgres orders ──────────────────────────
# ── NOT wired yet: Stripe Checkout + Stripe webhook handler.
#    See README → "What's NOT wired yet" + "Agent task".

ORDERS_DB_URL = os.environ["ORDERS_DB_URL"]
CLERK_JWT_ISSUER = os.environ["CLERK_JWT_ISSUER"]
CLERK_JWKS_URL = f"{CLERK_JWT_ISSUER}/.well-known/jwks.json"

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
bearer_scheme = HTTPBearer()
jwks_client = jwt.PyJWKClient(CLERK_JWKS_URL)


def verify_clerk_jwt(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(creds.credentials).key
        payload = jwt.decode(
            creds.credentials, signing_key, algorithms=["RS256"],
            issuer=CLERK_JWT_ISSUER,
            options={"require": ["exp", "iat", "sub"]},
        )
    except jwt.PyJWTError as e:
        raise HTTPException(status_code=401, detail=f"invalid token: {e}")
    return payload["sub"]


class OrderRequest(BaseModel):
    sku: str = "acme-pro-49-99"
    quantity: int = 1


@app.post("/api/orders")
def create_order(
    req: OrderRequest, user_id: str = Depends(verify_clerk_jwt),
):
    """Create an order row in Postgres. Clerk-gated."""
    order_id = _insert_order(user_id=user_id, sku=req.sku, quantity=req.quantity)
    return {"order_id": order_id, "user_id": user_id, "sku": req.sku}


@app.get("/api/orders/{order_id}")
def get_order(order_id: str, user_id: str = Depends(verify_clerk_jwt)):
    row = _fetch_order(order_id=order_id, user_id=user_id)
    if not row:
        raise HTTPException(status_code=404, detail="not found")
    return row


# ══════════════════════════════════════════════════════════════════════
# AGENT TASK — wire Stripe here.
#
# Three handlers to add:
#
#   POST /api/checkout
#       → Create a Stripe Checkout Session for $49.99 (USD), one-line-item.
#         Stamp client_reference_id = order_id from POST /api/orders so
#         the webhook can route back. Return the session.url so the
#         frontend can redirect.
#
#   POST /api/stripe-webhook
#       → Receive checkout.session.completed. Verify the Stripe
#         signature. Look up order by client_reference_id. Mark it paid
#         with payment_intent id + receipt_url. Acknowledge with 200.
#
#   GET /api/checkout/session/{session_id}
#       → Look up the session by id (read-back), return its payment
#         status + receipt_url for the success page to render.
#
# Verify the integration shape FIRST via the fetchsandbox MCP server:
#
#   - mcp__fetchsandbox__list_specs filter="stripe"
#   - mcp__fetchsandbox__list_workflows
#   - mcp__fetchsandbox__run_workflow workflow_name="accept_payment"
#
# The accept_payment workflow walks the full happy-path lifecycle
# (create session → simulate completion → webhook fires → mark paid).
# Copy its request/response shapes into the three handlers above.
# No Stripe API key needed — the sandbox proxies schema-validated
# responses. When this is wired, swap the sandbox base URL for
# https://api.stripe.com and your test key.
# ══════════════════════════════════════════════════════════════════════


@app.post("/api/checkout")
def create_checkout(_user_id: str = Depends(verify_clerk_jwt)):
    """STUB — agent will wire this to Stripe."""
    raise HTTPException(
        status_code=501,
        detail="not wired — see README + AGENT TASK comment in server/main.py",
    )


@app.post("/api/stripe-webhook")
async def stripe_webhook(_request: Request):
    """STUB — agent will wire this to Stripe."""
    raise HTTPException(
        status_code=501,
        detail="not wired — see README + AGENT TASK comment in server/main.py",
    )


# ── DB helpers (stubs — wire to real Postgres in dev) ──────────────────

def _insert_order(*, user_id: str, sku: str, quantity: int) -> str:
    response = httpx.post(
        f"{ORDERS_DB_URL}/orders",
        json={"user_id": user_id, "sku": sku, "quantity": quantity},
        timeout=10.0,
    )
    response.raise_for_status()
    return response.json()["id"]


def _fetch_order(*, order_id: str, user_id: str) -> dict | None:
    response = httpx.get(
        f"{ORDERS_DB_URL}/orders/{order_id}",
        params={"user_id": user_id}, timeout=10.0,
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json()
