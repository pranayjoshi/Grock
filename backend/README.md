# Grock - Grocery Shopping Chatbot Backend

A Python-based grocery shopping assistant powered by Google ADK (Agent Development Kit) with A2A (Agent-to-Agent) and UCP (Universal Commerce Protocol) support.

## Features

- **Product Search**: Search through 50+ grocery products across multiple categories
- **Recipe-to-Cart**: Add all ingredients for a recipe to your cart with one command
- **Saved Addresses**: Quick checkout with pre-saved delivery addresses
- **Smart Checkout**: Full cart management with quantity updates
- **Payment Processing**: Mock payment flow with UCP compliance

## Agent Tools

The Grock agent provides 13 tools:

1. `search_shopping_catalog` - Search for grocery products
2. `add_to_checkout` - Add items to cart
3. `remove_from_checkout` - Remove items from cart
4. `update_checkout` - Update item quantities
5. `get_checkout` - View current cart
6. `get_recipes` - List available recipes
7. `get_recipe_details` - Get recipe ingredients
8. `add_recipe_to_cart` - Add all recipe ingredients at once
9. `get_saved_addresses` - List saved delivery addresses
10. `use_saved_address` - Apply a saved address to checkout
11. `update_customer_details` - Update delivery information
12. `start_payment` - Initialize payment
13. `complete_checkout` - Finalize the order

## Setup

### Prerequisites

- Python 3.10+
- Google API Key (for Gemini LLM)

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# Set environment variables
export GOOGLE_API_KEY="your-api-key-here"
```

### Running the Server

```bash
python -m grock.main
```

The server will start on `http://localhost:10998`

## API Endpoints

- `GET /` - Agent card (A2A discovery)
- `POST /` - A2A JSON-RPC endpoint
- `GET /.well-known/ucp.json` - UCP merchant profile

## Data Files

Located in `src/grock/data/`:

- `products.json` - 50 grocery products
- `recipes.json` - 12 recipes with ingredient mappings
- `addresses.json` - 5 saved delivery addresses
- `ucp.json` - UCP merchant profile
- `agent_card.json` - A2A agent discovery card

## License

MIT
