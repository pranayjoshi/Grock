# Grock

<p align="center">
  <img src="docs/grock-logo.svg" alt="Grock logo" width="200" />
</p>

**Grock** is an AI-powered grocery shopping assistant. Chat in natural language to search products, discover recipes, add ingredients to your cart, and complete checkout with saved addresses and payment—all over the [A2A](https://a2a.dev) (Agent-to-Agent) and [UCP](https://ucp.dev) (Universal Commerce Protocol).

---

## Table of contents

- [Demo](#demo)
- [Overview](#overview)
- [Architecture](#architecture)
- [Message flow](#message-flow)
- [Features](#features)
- [Agent tools](#agent-tools)
- [Project structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [API & endpoints](#api--endpoints)
- [Data & customization](#data--customization)
- [Development notes](#development-notes)
- [License](#license)

---

## Demo

Watch the Grock demo — AI grocery chat, recipe shopping, cart, and checkout flow.

<p align="center">
  <video src="https://raw.githubusercontent.com/pranayjoshi/Grock/master/docs/Screen%20Recording%202026-03-05%20at%201.26.14%E2%80%AFPM.mov" controls width="720">Your browser does not support the video tag. <a href="https://github.com/pranayjoshi/Grock/blob/master/docs/Screen%20Recording%202026-03-05%20at%201.26.14%E2%80%AFPM.mov">Watch or download the demo (MOV)</a>.</video>
</p>

<p align="center">
  <img src="docs/message-flow.svg" alt="Message flow and agent tools" width="680" />
</p>

---

## Overview

Grock combines:

| Layer | Technology |
|-------|------------|
| **Agent** | [Google ADK](https://github.com/google/adk) (Agent Development Kit) with Gemini |
| **Protocol** | [A2A](https://a2a.dev) for chat and actions (JSON-RPC `message/send`) |
| **Commerce** | [UCP](https://ucp.dev) for checkout, fulfillment, and payment |
| **Backend** | Python 3.10+, Starlette, Uvicorn |
| **Frontend** | Next.js 15, React 19, Tailwind CSS, TypeScript |

The backend exposes an A2A agent that implements UCP shopping (checkout, fulfillment, discount). The web client talks to the agent via JSON-RPC and renders the chat, cart, addresses, payment cards, and a **Confirm Purchase** flow.

---

## Architecture

- **Web client** — Next.js app with chat UI and checkout panel. Sends messages with `X-A2A-Extensions` and `UCP-Agent` profile URL.
- **Grock backend** — A2A server that runs the ADK agent (Gemini), resolves UCP metadata, and invokes tools against the in-memory store.
- **Data & store** — Products, recipes, addresses, payment cards (from JSON); checkouts and orders in memory; mock payment processor.

---

## Message flow

<p align="center">
  <img src="docs/message-flow.svg" alt="Message flow and agent tools" width="680" />
</p>

**End-to-end flow:**

1. **User** sends a message (e.g. “I want to make pasta carbonara”, “Use my home address”, “Show my cart”).
2. **Frontend** `POST`s to the backend with `message/send`, including UCP extension headers.
3. **Backend** resolves the UCP profile, builds session state (checkout id, payment data if present), and runs the ADK agent.
4. **ADK agent** calls tools (search, recipes, cart, address, payment); the store returns checkout and typed results.
5. **Response** is merged into A2A parts; the frontend parses `a2a.ucp.checkout`, `a2a.product_results`, `a2a.recipe_results`, `a2a.addresses`, `a2a.payment_cards` and updates the chat and checkout panel.

**Sequence (Mermaid):**

```mermaid
sequenceDiagram
  participant U as User
  participant F as Frontend
  participant B as Backend (A2A)
  participant A as ADK Agent
  participant S as Store

  U->>F: Message / action
  F->>B: message/send (A2A + UCP)
  B->>A: Run with state
  A->>S: Tools (search, cart, address, payment)
  S-->>A: Checkout / results
  A-->>B: Response + tool results
  B-->>F: Parts (text + data)
  F-->>U: Update chat + cart
```

---

## Features

- **Product search** — Search the catalog by name, category, or ingredient (e.g. “organic milk”, “fresh salmon”, “dairy products”).
- **Recipe shopping** — Say a dish name; Grock finds the recipe and adds all ingredients to the cart (e.g. “I want to make spaghetti carbonara”, “Add ingredients for chicken stir fry”).
- **Cart management** — Add, remove, update quantities; view cart and totals (subtotal, delivery, tax).
- **Saved addresses** — Use “Use my home address” or “Deliver to my work address”; addresses come from `addresses.json`.
- **Saved payment cards** — Choose a saved card in the UI or by name (e.g. “Use my Personal Visa”); then click **Confirm Purchase** to complete the order.
- **End-to-end checkout** — Subtotal, delivery options, tax, and order confirmation with a mock payment processor.

---

## Agent tools

The ADK agent uses these tools (defined in `backend/src/grock/agent.py`):

| Category | Tool | Description |
|----------|------|-------------|
| **Product** | `search_shopping_catalog(query)` | Search products by name, category, or keyword; returns `a2a.product_results`. |
| **Recipe** | `search_recipes(query)` | Search recipes by name, cuisine, or category. |
| | `get_all_recipes()` | Return all available recipes. |
| | `add_recipe_to_checkout(recipe_name)` | Add all ingredients for a recipe to the current checkout. |
| **Address** | `get_saved_addresses()` | Return saved delivery addresses. |
| | `use_saved_address(address_label)` | Set delivery to a saved address (e.g. Home, Work). |
| **Checkout** | `add_to_checkout(product_id, quantity)` | Add a product to the cart. |
| | `remove_from_checkout(product_id)` | Remove a product from the cart. |
| | `update_checkout(product_id, quantity)` | Update quantity of a product. |
| | `get_checkout()` | Get current checkout (items, totals, fulfillment). |
| | `update_customer_details(...)` | Set delivery address (and optionally email); then starts payment flow. |
| **Payment** | `get_saved_payment_cards()` | Return saved payment cards (e.g. Visa). |
| | `use_saved_card(card_label)` | Select a saved card for payment. |
| | `start_payment()` | Ensure checkout has address/email; set status to `ready_for_complete` and return payment cards if ready. |
| | `complete_checkout()` | Process payment and place order (uses mock payment processor). |

Tool results are normalized into A2A data parts (e.g. `a2a.ucp.checkout`, `a2a.product_results`) so the frontend can drive the cart, addresses, cards, and Confirm Purchase from a single response model.

---

## Project structure

```
Grock/
├── backend/                      # A2A + ADK agent server
│   ├── src/grock/
│   │   ├── agent.py              # ADK agent + all tools
│   │   ├── agent_executor.py     # A2A ↔ ADK bridge, UCP state
│   │   ├── store.py              # In-memory grocery store
│   │   ├── payment_processor.py  # Mock payment processor
│   │   ├── main.py               # Server entry (grock CLI)
│   │   ├── constants.py          # State keys, UCP keys, defaults
│   │   ├── ucp_profile_resolver.py
│   │   ├── a2a_extensions/
│   │   └── data/                 # JSON data and config
│   │       ├── agent_card.json   # A2A agent card
│   │       ├── ucp.json          # UCP profile + payment handlers
│   │       ├── products.json
│   │       ├── recipes.json
│   │       ├── addresses.json
│   │       ├── payment_cards.json
│   │       └── images/
│   ├── pyproject.toml
│   └── .env.example
├── frontend/                     # Next.js chat + checkout UI
│   ├── app/
│   │   ├── page.tsx              # Main chat + checkout page
│   │   ├── layout.tsx
│   │   └── api/profile/ucp.json/ # UCP profile route (optional)
│   ├── components/               # ChatMessage, CheckoutPanel, etc.
│   ├── lib/
│   │   ├── a2a-client.ts         # sendMessage, completePayment, parse
│   │   └── utils.ts
│   ├── types/
│   └── package.json
├── docs/
│   ├── grock-logo.svg
│   ├── grock-logo.png
│   ├── message-flow.svg
│   └── Screen Recording 2026-03-05 at 1.26.14 PM.mov
└── README.md
```

---

## Installation

### Prerequisites

- **Python 3.10+** (backend)
- **Node.js 18+** and npm (frontend)
- **Google API key** for [Gemini](https://ai.google.dev/) (used by ADK)

### Backend

From the repository root:

```bash
cd backend

# Create venv and install (e.g. with uv)
uv venv && source .venv/bin/activate   # On Windows: .venv\Scripts\activate
uv pip install -e .

# Or with pip
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

Set your API key (required):

```bash
cp .env.example .env
# Edit .env: set GOOGLE_API_KEY=your_key
```

Run the agent server (default: `http://localhost:10998`):

```bash
grock
# Or: python -m grock.main
# Optional: grock --host 0.0.0.0 --port 10998
```

### Frontend

From the repository root:

```bash
cd frontend
npm install
npm run dev
```

Default app URL: `http://localhost:3000`.

### Run the app

1. Start the backend (`grock` in `backend/`).
2. Start the frontend (`npm run dev` in `frontend/`).
3. Open `http://localhost:3000` in your browser.
4. Chat with Grock: search products, add recipes, use saved addresses, select a payment card, and click **Confirm Purchase** to place an order.

---

## Configuration

### Backend (`backend/.env`)

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | Yes | Google AI API key for Gemini |
| `HOST` | No | Bind host (default `localhost`) |
| `PORT` | No | Port (default `10998`) |

### Frontend

The frontend reads:

- **`NEXT_PUBLIC_AGENT_URL`** — A2A agent base URL (default `http://localhost:10998`).
- **`NEXT_PUBLIC_UCP_PROFILE_URL`** — UCP profile URL the client sends in the `UCP-Agent` header (default `http://localhost:3000/profile/ucp.json`).

For local dev, ensure the backend port matches `NEXT_PUBLIC_AGENT_URL`. The UCP profile must be reachable at `NEXT_PUBLIC_UCP_PROFILE_URL` (e.g. serve the backend’s `ucp.json` at the frontend’s `/profile/ucp.json` route if needed).

---

## API & endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /.well-known/agent.json` | A2A agent card (capabilities, skills, extensions) |
| `POST /` | A2A JSON-RPC (`message/send`) — main chat and action endpoint |
| `GET /.well-known/ucp` | UCP merchant profile (services, capabilities, payment handlers) |
| `GET /images/*` | Static product images |

The frontend uses `message/send` with:

- `X-A2A-Extensions: https://ucp.dev/specification/reference?v=2026-01-11`
- `UCP-Agent: profile="<NEXT_PUBLIC_UCP_PROFILE_URL>"`

Structured payment data for **Confirm Purchase** is sent in message parts (`a2a.ucp.checkout.payment_data`, `a2a.ucp.checkout.risk_signals`).

---

## Data & customization

Under `backend/src/grock/data/`:

| File | Purpose |
|------|---------|
| `products.json` | Catalog (ids, names, prices, categories, images) |
| `recipes.json` | Recipes and ingredient → product mappings |
| `addresses.json` | Saved delivery addresses (Home, Work, etc.) |
| `payment_cards.json` | Saved payment instruments (mock) |
| `ucp.json` | UCP profile and payment handler config |
| `agent_card.json` | A2A agent name, description, skills, extensions |

Editing these files lets you change products, recipes, addresses, and cards without changing code. The store is in-memory; restarting the backend resets checkouts and orders.

---

## Development notes

- **Session state** — The executor uses `InMemorySessionService`; session (and checkout id) is keyed by `context_id` from the client.
- **UCP profile** — The backend serves its own UCP at `/.well-known/ucp`; the frontend’s `UCP-Agent` header can point to a copy at `NEXT_PUBLIC_UCP_PROFILE_URL` for same-origin or CORS.
- **Confirm Purchase** — The checkout panel shows the Confirm button when the checkout has delivery details (e.g. fulfillment/delivery in totals) or status `ready_for_complete`. Payment is completed via `completePayment()` with the selected card data.

---

## License

Licensed under the Apache License, Version 2.0. See the [LICENSE](LICENSE) file in the repository root.
