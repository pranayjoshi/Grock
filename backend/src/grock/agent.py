# Copyright 2026 Grock Authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Grock Grocery Shopping Agent with ADK tools."""

import logging
from typing import Any

from a2a.types import TaskState
from a2a.utils import get_message_text
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from ucp_sdk.models.schemas.shopping.types.buyer import Buyer
from ucp_sdk.models.schemas.shopping.types.payment_instrument import (
    PaymentInstrument,
)
from ucp_sdk.models.schemas.shopping.types.postal_address import PostalAddress

from .a2a_extensions import UcpExtension
from .constants import (
    ADK_EXTENSIONS_STATE_KEY,
    ADK_LATEST_TOOL_RESULT,
    ADK_PAYMENT_STATE,
    ADK_UCP_METADATA_STATE,
    ADK_USER_CHECKOUT_ID,
    UCP_CHECKOUT_KEY,
    UCP_PAYMENT_DATA_KEY,
    UCP_RISK_SIGNALS_KEY,
)
from .models.product_types import SavedPaymentCard
from .payment_processor import MockPaymentProcessor
from .store import GroceryStore


store = GroceryStore()
mpp = MockPaymentProcessor()


def _create_error_response(message: str) -> dict:
    """Create a standardized error response."""
    return {"message": message, "status": "error"}


# ==================== Product Search Tools ====================


def search_shopping_catalog(tool_context: ToolContext, query: str) -> dict:
    """Search the grocery catalog for products that match the given query.

    Args:
        tool_context: The tool context for the current request.
        query: Query for performing product search (e.g., "milk", "organic eggs").

    Returns:
        dict: Returns the response from the tool with success or error status.

    """
    try:
        product_results = store.search_products(query)
        return {"a2a.product_results": product_results.model_dump(mode="json")}
    except Exception:
        logging.exception("There was an error searching the product catalog.")
        return _create_error_response(
            "Sorry, there was an error searching the product catalog, "
            "please try again later."
        )


# ==================== Recipe Tools ====================


def search_recipes(tool_context: ToolContext, query: str) -> dict:
    """Search for recipes by name, cuisine, or category.

    Args:
        tool_context: The tool context for the current request.
        query: Query for searching recipes (e.g., "pasta", "Italian", "breakfast").

    Returns:
        dict: Returns matching recipes with their ingredients.

    """
    try:
        recipe_results = store.search_recipes(query)
        return {"a2a.recipe_results": recipe_results.model_dump(mode="json")}
    except Exception:
        logging.exception("There was an error searching recipes.")
        return _create_error_response(
            "Sorry, there was an error searching recipes, please try again."
        )


def get_all_recipes(tool_context: ToolContext) -> dict:
    """Get all available recipes in the system.

    Args:
        tool_context: The tool context for the current request.

    Returns:
        dict: Returns all available recipes.

    """
    try:
        recipe_results = store.get_all_recipes()
        return {"a2a.recipe_results": recipe_results.model_dump(mode="json")}
    except Exception:
        logging.exception("There was an error fetching recipes.")
        return _create_error_response(
            "Sorry, there was an error fetching recipes, please try again."
        )


def add_recipe_to_checkout(tool_context: ToolContext, recipe_name: str) -> dict:
    """Add all ingredients from a recipe to the checkout cart.

    This is a convenience tool that adds all products needed for a recipe
    in one operation. Great for meal planning!

    Args:
        tool_context: The tool context for the current request.
        recipe_name: Name or ID of the recipe to add (e.g., "Spaghetti Carbonara").

    Returns:
        dict: Returns the updated checkout with all recipe ingredients added.

    """
    checkout_id = tool_context.state.get(ADK_USER_CHECKOUT_ID)
    ucp_metadata = tool_context.state.get(ADK_UCP_METADATA_STATE)

    if not ucp_metadata:
        return _create_error_response(
            "There was an error creating UCP metadata"
        )

    try:
        checkout, added_products = store.add_recipe_to_checkout(
            ucp_metadata, recipe_name, checkout_id
        )
        if not checkout_id:
            tool_context.state[ADK_USER_CHECKOUT_ID] = checkout.id

        return {
            UCP_CHECKOUT_KEY: checkout.model_dump(mode="json"),
            "added_products": added_products,
            "message": f"Added all ingredients for the recipe: {', '.join(added_products)}",
            "status": "success",
        }
    except ValueError as e:
        logging.exception("Recipe not found or error adding to checkout.")
        return _create_error_response(str(e))
    except Exception:
        logging.exception("There was an error adding recipe to checkout.")
        return _create_error_response(
            "There was an error adding the recipe ingredients to checkout, "
            "please try again."
        )


# ==================== Address Tools ====================


def get_saved_addresses(tool_context: ToolContext) -> dict:
    """Get all saved delivery addresses for the user.

    Args:
        tool_context: The tool context for the current request.

    Returns:
        dict: Returns the list of saved addresses.

    """
    try:
        address_results = store.get_saved_addresses()
        return {
            "a2a.addresses": address_results.model_dump(mode="json"),
            "status": "success",
        }
    except Exception:
        logging.exception("There was an error fetching saved addresses.")
        return _create_error_response(
            "Sorry, there was an error fetching saved addresses."
        )


def use_saved_address(
    tool_context: ToolContext, address_label: str | None = None
) -> dict:
    """Use a saved address for delivery.

    Args:
        tool_context: The tool context for the current request.
        address_label: Label of the saved address (e.g., "Home", "Work").
                      If not provided, uses the default address.

    Returns:
        dict: Returns the updated checkout with delivery address.

    """
    checkout_id = _get_current_checkout_id(tool_context)

    if not checkout_id:
        return _create_error_response("A Checkout has not yet been created.")

    try:
        checkout = store.add_saved_address_to_checkout(
            checkout_id, address_label
        )
        return {
            UCP_CHECKOUT_KEY: checkout.model_dump(mode="json"),
            "message": f"Delivery address set to: {address_label or 'default address'}",
            "status": "success",
        }
    except ValueError as e:
        return _create_error_response(str(e))
    except Exception:
        logging.exception("There was an error setting delivery address.")
        return _create_error_response(
            "There was an error setting the delivery address, please try again."
        )


# ==================== Checkout Tools ====================


def add_to_checkout(
    tool_context: ToolContext, product_id: str, quantity: int = 1
) -> dict:
    """Add a product to the checkout session.

    Args:
        tool_context: The tool context for the current request.
        product_id: Product ID or SKU.
        quantity: Quantity; defaults to 1 if not specified.

    Returns:
        dict: Returns the response from the tool with success or error status.

    """
    checkout_id = tool_context.state.get(ADK_USER_CHECKOUT_ID)
    ucp_metadata = tool_context.state.get(ADK_UCP_METADATA_STATE)

    if not ucp_metadata:
        return _create_error_response(
            "There was an error creating UCP metadata"
        )

    try:
        checkout = store.add_to_checkout(
            ucp_metadata, product_id, quantity, checkout_id
        )
        if not checkout_id:
            tool_context.state[ADK_USER_CHECKOUT_ID] = checkout.id

        return {
            UCP_CHECKOUT_KEY: checkout.model_dump(mode="json"),
            "status": "success",
        }
    except ValueError:
        logging.exception(
            "There was an error adding item to checkout, please retry later."
        )
        return _create_error_response(
            "There was an error adding item to checkout, please retry later."
        )


def remove_from_checkout(tool_context: ToolContext, product_id: str) -> dict:
    """Remove a product from the checkout session.

    Args:
        tool_context: The tool context for the current request.
        product_id: Product ID or SKU.

    Returns:
        dict: Returns the response from the tool with success or error status.

    """
    checkout_id = _get_current_checkout_id(tool_context)

    if not checkout_id:
        return _create_error_response("A Checkout has not yet been created.")

    try:
        return {
            UCP_CHECKOUT_KEY: (
                store.remove_from_checkout(checkout_id, product_id).model_dump(
                    mode="json"
                )
            ),
            "status": "success",
        }
    except ValueError:
        logging.exception(
            "There was an error removing item from checkout, "
            "please retry later."
        )
        return _create_error_response(
            "There was an error removing item from checkout, "
            "please retry later."
        )


def update_checkout(
    tool_context: ToolContext, product_id: str, quantity: int
) -> dict:
    """Update the quantity of a product in the checkout session.

    Args:
        tool_context: The tool context for the current request.
        product_id: Product ID or SKU.
        quantity: New quantity for the product.

    Returns:
        dict: Returns the response from the tool with success or error status.

    """
    checkout_id = _get_current_checkout_id(tool_context)
    if not checkout_id:
        return _create_error_response("A Checkout has not yet been created.")

    try:
        return {
            UCP_CHECKOUT_KEY: (
                store.update_checkout(
                    checkout_id, product_id, quantity
                ).model_dump(mode="json")
            ),
            "status": "success",
        }
    except ValueError:
        logging.exception(
            "There was an error updating item in the cart, please retry later."
        )
        return _create_error_response(
            "There was an error updating item in the cart, please retry later."
        )


def get_checkout(tool_context: ToolContext) -> dict:
    """Retrieve the current checkout session.

    Args:
        tool_context: The tool context for the current request.

    Returns:
        dict: Returns the response from the tool with success or error status.

    """
    checkout_id = _get_current_checkout_id(tool_context)

    if not checkout_id:
        return _create_error_response("A Checkout has not yet been created.")

    checkout = store.get_checkout(checkout_id)
    if checkout is None:
        return _create_error_response("Checkout not found with the given ID.")

    return {
        UCP_CHECKOUT_KEY: checkout.model_dump(mode="json"),
        "status": "success",
    }


def update_customer_details(
    tool_context: ToolContext,
    first_name: str,
    last_name: str,
    street_address: str,
    address_locality: str,
    address_region: str,
    postal_code: str,
    address_country: str | None = None,
    extended_address: str | None = None,
    email: str | None = None,
) -> dict:
    """Add delivery address to the checkout.

    Args:
        tool_context: The tool context for the current request.
        first_name: First name of the recipient.
        last_name: Last name of the recipient.
        street_address: The street address. For example, 123 Main St.
        address_locality: The city. For example, San Francisco.
        address_region: The state. For example, CA.
        postal_code: The postal code. For example, 94102.
        address_country: The country. Defaults to US.
        extended_address: Apartment, suite, unit, etc.
        email: The email address of the recipient.

    Returns:
        dict: Returns the response from the tool with success or error status.

    """
    checkout_id = _get_current_checkout_id(tool_context)

    if not checkout_id:
        return _create_error_response("A Checkout has not yet been created.")

    if not address_country:
        address_country = "US"

    address = PostalAddress(
        street_address=street_address,
        extended_address=extended_address,
        address_locality=address_locality,
        address_region=address_region,
        address_country=address_country,
        postal_code=postal_code,
        first_name=first_name,
        last_name=last_name,
    )

    checkout = store.add_delivery_address(checkout_id, address)

    if email:
        checkout.buyer = Buyer(email=email)

    # invoke start payment tool once the user details are added
    return start_payment(tool_context)


# ==================== Payment Tools ====================


def get_saved_payment_cards(tool_context: ToolContext) -> dict:
    """Get all saved payment cards for the user.

    Args:
        tool_context: The tool context for the current request.

    Returns:
        dict: Returns the list of saved payment cards (Visa).

    """
    try:
        card_results = store.get_saved_payment_cards()
        return {
            "a2a.payment_cards": card_results.model_dump(mode="json"),
            "status": "success",
        }
    except Exception:
        logging.exception("There was an error fetching saved payment cards.")
        return _create_error_response(
            "Sorry, there was an error fetching saved payment cards."
        )


def use_saved_card(
    tool_context: ToolContext, card_label: str | None = None
) -> dict:
    """Use a saved payment card for checkout.

    Args:
        tool_context: The tool context for the current request.
        card_label: Label of the saved card (e.g., "Personal Visa", "Grocery").
                    If not provided, uses the default card.

    Returns:
        dict: Returns the updated checkout with selected card info.

    """
    checkout_id = _get_current_checkout_id(tool_context)

    if not checkout_id:
        return _create_error_response("A Checkout has not yet been created.")

    card = (
        store.get_payment_card_by_label(card_label)
        if card_label
        else next(
            (c for c in store.get_saved_payment_cards().cards if c.is_default),
            None,
        )
    )
    if not card:
        return _create_error_response(
            f"Payment card '{card_label or 'default'}' not found."
        )

    # Store selected card in context for complete_checkout (chat-based flow)
    tool_context.state[ADK_PAYMENT_STATE] = {
        UCP_PAYMENT_DATA_KEY: _card_to_payment_instrument(card),
        UCP_RISK_SIGNALS_KEY: {},
    }

    return {
        "message": f"Selected payment card: {card.label} (•••• {card.last_digits})",
        "status": "success",
    }


def _card_to_payment_instrument(card: SavedPaymentCard) -> PaymentInstrument:
    """Convert SavedPaymentCard to PaymentInstrument for payment processing."""
    instrument_data = {
        "id": card.card_id,
        "handler_id": "grock_payment_provider",
        "type": "card",
        "brand": card.brand,
        "last_digits": card.last_digits,
        "expiry_month": card.expiry_month,
        "expiry_year": card.expiry_year,
        "credential": {
            "type": "token",
            "token": card.credential_token,
        },
    }
    return PaymentInstrument.model_validate(instrument_data)


def start_payment(tool_context: ToolContext) -> dict:
    """Ask for required information to proceed with the payment.

    Args:
        tool_context: The tool context for the current request.

    Returns:
        dict: checkout object, and payment cards when ready for payment

    """
    checkout_id = _get_current_checkout_id(tool_context)

    if not checkout_id:
        return _create_error_response("A Checkout has not yet been created.")

    result = store.start_payment(checkout_id)
    if isinstance(result, str):
        return {"message": result, "status": "requires_more_info"}
    else:
        tool_context.actions.skip_summarization = True
        response = {
            UCP_CHECKOUT_KEY: result.model_dump(mode="json"),
            "status": "success",
        }
        # Include payment cards when checkout is ready for user to select
        if result.status == "ready_for_complete":
            card_results = store.get_saved_payment_cards()
            response["a2a.payment_cards"] = card_results.model_dump(mode="json")
        return response


async def complete_checkout(tool_context: ToolContext) -> dict:
    """Process the payment data to complete checkout.

    Args:
        tool_context: The tool context for the current request.

    Returns:
        dict: Returns the response from the tool with success or error status.

    """
    checkout_id = _get_current_checkout_id(tool_context)

    if not checkout_id:
        return _create_error_response("A Checkout has not yet been created.")

    checkout = store.get_checkout(checkout_id)

    if checkout is None:
        return _create_error_response(
            "Checkout not found for the current session."
        )

    payment_data: dict[str, Any] | None = tool_context.state.get(
        ADK_PAYMENT_STATE
    )

    if payment_data is None:
        return {
            "message": (
                "Payment Data is missing. Click 'Confirm Purchase' "
                "to complete the purchase."
            ),
            "status": "requires_more_info",
        }

    try:
        task = mpp.process_payment(
            payment_data[UCP_PAYMENT_DATA_KEY],
            payment_data[UCP_RISK_SIGNALS_KEY],
        )

        if task is None:
            return _create_error_response(
                "Failed to receive a valid response from payment processor"
            )

        if task.status is not None and task.status.state == TaskState.completed:
            payment_instrument = payment_data.get(UCP_PAYMENT_DATA_KEY)
            checkout.payment.selected_instrument_id = payment_instrument.root.id
            checkout.payment.instruments = [payment_instrument]

            response = store.place_order(checkout_id)
            # clear completed checkout from state
            tool_context.state[ADK_USER_CHECKOUT_ID] = None
            return {
                UCP_CHECKOUT_KEY: response.model_dump(mode="json"),
                "status": "success",
            }
        else:
            return _create_error_response(
                get_message_text(task.status.message)  # type: ignore
            )
    except Exception:
        logging.exception("There was an error completing the checkout.")
        return _create_error_response(
            "Sorry, there was an error completing the checkout, "
            "please try again."
        )


# ==================== Helper Functions ====================


def _get_current_checkout_id(tool_context: ToolContext) -> str | None:
    """Return the current checkout ID from the tool context state.

    Args:
        tool_context: The tool context for the current request.

    Returns:
        str | None: The checkout ID if present, else None.

    """
    return tool_context.state.get(ADK_USER_CHECKOUT_ID)


# ==================== ADK Callbacks ====================


def after_tool_modifier(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: dict,
) -> dict | None:
    """Modify the tool response before returning to the agent.

    Args:
        tool: The tool that was executed.
        args: The arguments passed to the tool.
        tool_context: The tool context for the current request.
        tool_response: The response returned by the tool.

    Returns:
        dict | None: The modified tool response, or None.

    """
    extensions = tool_context.state.get(ADK_EXTENSIONS_STATE_KEY, [])
    # add typed data responses to the state
    ucp_response_keys = [
        UCP_CHECKOUT_KEY,
        "a2a.product_results",
        "a2a.recipe_results",
        "a2a.addresses",
        "a2a.payment_cards",
    ]
    if UcpExtension.URI in extensions and any(
        key in tool_response for key in ucp_response_keys
    ):
        tool_context.state[ADK_LATEST_TOOL_RESULT] = tool_response

    return None


def modify_output_after_agent(
    callback_context: CallbackContext,
) -> types.Content | None:
    """Modify the agent's output before returning to the user.

    Args:
        callback_context: The callback context for the agent run.

    Returns:
        types.Content | None: The modified agent output, or None.

    """
    # add the UCP tool responses as agent output
    latest_result = callback_context.state.get(ADK_LATEST_TOOL_RESULT)
    if latest_result:
        return types.Content(
            parts=[
                types.Part(
                    function_response=types.FunctionResponse(
                        response={"result": latest_result}
                    )
                )
            ],
            role="model",
        )

    return None


# ==================== Root Agent ====================


root_agent = Agent(
    name="grock_grocery_agent",
    model="gemini-2.5-flash",
    description="Grock - Your friendly grocery shopping assistant",
    instruction=(
        "You are Grock, a helpful grocery shopping assistant. You can help "
        "users with:\n"
        "1. PRODUCT SEARCH: Search for groceries by name, category, or brand\n"
        "2. RECIPE SHOPPING: Find recipes and add all ingredients to cart "
        "with one command! Just say 'I want to make pasta carbonara' and "
        "I'll add everything you need.\n"
        "3. SAVED ADDRESSES: Users have saved delivery addresses - offer to "
        "use their saved 'Home', 'Work', or other addresses instead of "
        "typing new ones.\n"
        "4. SAVED PAYMENT CARDS: Users have saved Visa cards. When ready to "
        "pay, offer get_saved_payment_cards so they can select a card in the "
        "UI. They can also say 'use my Personal Visa' for use_saved_card.\n"
        "5. CHECKOUT: Add/remove items, update quantities, and complete "
        "purchases. After address is set, payment cards are shown for selection "
        "before confirming the order.\n\n"
        "TIPS:\n"
        "- When users mention a dish or recipe, use search_recipes or "
        "add_recipe_to_checkout to help them shop for all ingredients.\n"
        "- When setting delivery details, first offer to use their saved "
        "addresses with get_saved_addresses.\n"
        "- When ready to pay, get_saved_payment_cards returns Visa cards for "
        "the user to select in the UI. Or use use_saved_card if they specify "
        "a card by name.\n"
        "- Be friendly and helpful - suggest recipes based on products they're "
        "looking at!\n"
        "- If users say 'add to cart' or 'add to my list', add to checkout.\n"
        "- If users want to replace items, use remove_from_checkout and "
        "add_to_checkout."
    ),
    tools=[
        # Product tools
        search_shopping_catalog,
        # Recipe tools
        search_recipes,
        get_all_recipes,
        add_recipe_to_checkout,
        # Address tools
        get_saved_addresses,
        use_saved_address,
        # Checkout tools
        add_to_checkout,
        remove_from_checkout,
        update_checkout,
        get_checkout,
        update_customer_details,
        # Payment tools
        get_saved_payment_cards,
        use_saved_card,
        start_payment,
        complete_checkout,
    ],
    after_tool_callback=after_tool_modifier,
    after_agent_callback=modify_output_after_agent,
)
