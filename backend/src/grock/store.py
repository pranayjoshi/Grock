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

"""Grock Grocery Store - In-memory store with recipe support."""

import json
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from pydantic import AnyUrl
from ucp_sdk.models.schemas.shopping.checkout_resp import (
    CheckoutResponse as Checkout,
)
from ucp_sdk.models.schemas.shopping.fulfillment_resp import (
    Checkout as FulfillmentCheckout,
)
from ucp_sdk.models.schemas.shopping.fulfillment_resp import Fulfillment
from ucp_sdk.models.schemas.shopping.payment_resp import PaymentResponse
from ucp_sdk.models.schemas.shopping.types.fulfillment_destination_resp import (
    FulfillmentDestinationResponse,
)
from ucp_sdk.models.schemas.shopping.types.fulfillment_group_resp import (
    FulfillmentGroupResponse,
)
from ucp_sdk.models.schemas.shopping.types.fulfillment_method_resp import (
    FulfillmentMethodResponse,
)
from ucp_sdk.models.schemas.shopping.types.fulfillment_option_resp import (
    FulfillmentOptionResponse,
)
from ucp_sdk.models.schemas.shopping.types.fulfillment_resp import (
    FulfillmentResponse,
)
from ucp_sdk.models.schemas.shopping.types.item_resp import ItemResponse as Item
from ucp_sdk.models.schemas.shopping.types.line_item_resp import (
    LineItemResponse as LineItem,
)
from ucp_sdk.models.schemas.shopping.types.order_confirmation import (
    OrderConfirmation,
)
from ucp_sdk.models.schemas.shopping.types.postal_address import PostalAddress
from ucp_sdk.models.schemas.shopping.types.shipping_destination_resp import (
    ShippingDestinationResponse,
)
from ucp_sdk.models.schemas.shopping.types.total_resp import (
    TotalResponse as Total,
)
from ucp_sdk.models.schemas.ucp import ResponseCheckout as UcpMetadata

from .constants import DEFAULT_CURRENCY, DEFAULT_TAX_RATE
from .helpers import get_checkout_type
from .models.product_types import (
    AddressResults,
    ImageObject,
    PaymentCardResults,
    Product,
    ProductResults,
    Recipe,
    RecipeResults,
    SavedAddress,
    SavedPaymentCard,
)


class GroceryStore:
    """Grock Grocery Store with recipe and address support.

    Uses in-memory data structures to store products, recipes,
    checkouts, addresses, and orders.
    """

    def __init__(self):
        """Initialize the grocery store."""
        self._products: dict[str, Product] = {}
        self._recipes: dict[str, Recipe] = {}
        self._addresses: dict[str, SavedAddress] = {}
        self._payment_cards: dict[str, SavedPaymentCard] = {}
        self._checkouts: dict[str, Checkout] = {}
        self._orders: dict[str, Checkout] = {}
        self._ucp_metadata: dict = {}

        self._initialize_data()

    def _initialize_data(self):
        """Load all data from JSON files."""
        base_path = Path(__file__).parent / "data"

        # Load UCP metadata
        ucp_path = base_path / "ucp.json"
        with ucp_path.open() as f:
            self._ucp_metadata = json.load(f)

        # Load products
        products_path = base_path / "products.json"
        with products_path.open() as f:
            products_data = json.load(f)
            for product_data in products_data:
                product = Product.model_validate(product_data)
                self._products[product.product_id] = product

        # Load recipes
        recipes_path = base_path / "recipes.json"
        with recipes_path.open() as f:
            recipes_data = json.load(f)
            for recipe_data in recipes_data:
                recipe = Recipe.model_validate(recipe_data)
                self._recipes[recipe.recipe_id] = recipe

        # Load addresses
        addresses_path = base_path / "addresses.json"
        with addresses_path.open() as f:
            addresses_data = json.load(f)
            for address_data in addresses_data:
                address = SavedAddress.model_validate(address_data)
                self._addresses[address.address_id] = address

        # Load payment cards
        cards_path = base_path / "payment_cards.json"
        with cards_path.open() as f:
            cards_data = json.load(f)
            for card_data in cards_data:
                card = SavedPaymentCard.model_validate(card_data)
                self._payment_cards[card.card_id] = card

    # ==================== Product Methods ====================

    def search_products(self, query: str) -> ProductResults:
        """Search the product catalog for products matching the query.

        Args:
            query: Search query string

        Returns:
            ProductResults with matching products
        """
        all_products = list(self._products.values())
        matching_products = {}

        keywords = query.lower().split()
        for keyword in keywords:
            for product in all_products:
                if product.product_id in matching_products:
                    continue

                # Search in name, description, and category
                searchable = " ".join(
                    filter(
                        None,
                        [
                            product.name.lower(),
                            (product.description or "").lower(),
                            (product.category or "").lower(),
                            product.brand.name.lower() if product.brand else "",
                        ],
                    )
                )

                if keyword in searchable:
                    matching_products[product.product_id] = product

        product_list = list(matching_products.values())
        if not product_list:
            return ProductResults(
                results=[], content=f"No products found for '{query}'"
            )

        return ProductResults(
            results=product_list,
            content=f"Found {len(product_list)} products matching '{query}'",
        )

    def get_product(self, product_id: str) -> Product | None:
        """Get a product by ID."""
        return self._products.get(product_id)

    def get_all_products(self) -> ProductResults:
        """Get all products in the catalog."""
        return ProductResults(
            results=list(self._products.values()),
            content=f"Total {len(self._products)} products available",
        )

    # ==================== Recipe Methods ====================

    def search_recipes(self, query: str) -> RecipeResults:
        """Search recipes by name, cuisine, or category.

        Args:
            query: Search query string

        Returns:
            RecipeResults with matching recipes
        """
        matching_recipes = []
        query_lower = query.lower()

        for recipe in self._recipes.values():
            searchable = " ".join(
                filter(
                    None,
                    [
                        recipe.name.lower(),
                        (recipe.description or "").lower(),
                        (recipe.cuisine or "").lower(),
                        (recipe.category or "").lower(),
                    ],
                )
            )

            if query_lower in searchable:
                matching_recipes.append(recipe)

        if not matching_recipes:
            return RecipeResults(
                results=[], content=f"No recipes found for '{query}'"
            )

        return RecipeResults(
            results=matching_recipes,
            content=f"Found {len(matching_recipes)} recipes matching '{query}'",
        )

    def get_recipe(self, recipe_id: str) -> Recipe | None:
        """Get a recipe by ID."""
        return self._recipes.get(recipe_id)

    def get_recipe_by_name(self, name: str) -> Recipe | None:
        """Find a recipe by name (case-insensitive partial match)."""
        name_lower = name.lower()
        for recipe in self._recipes.values():
            if name_lower in recipe.name.lower():
                return recipe
        return None

    def get_all_recipes(self) -> RecipeResults:
        """Get all available recipes."""
        return RecipeResults(
            results=list(self._recipes.values()),
            content=f"Total {len(self._recipes)} recipes available",
        )

    def add_recipe_to_checkout(
        self,
        metadata: UcpMetadata,
        recipe_id: str,
        checkout_id: str | None = None,
    ) -> tuple[Checkout, list[str]]:
        """Add all ingredients from a recipe to checkout.

        Args:
            metadata: UCP metadata object
            recipe_id: Recipe ID or recipe name
            checkout_id: Existing checkout ID (optional)

        Returns:
            Tuple of (Checkout, list of added product names)
        """
        # Try to find recipe by ID first, then by name
        recipe = self.get_recipe(recipe_id)
        if not recipe:
            recipe = self.get_recipe_by_name(recipe_id)

        if not recipe:
            raise ValueError(f"Recipe '{recipe_id}' not found")

        added_products = []
        current_checkout_id = checkout_id

        for ingredient in recipe.ingredients:
            product = self.get_product(ingredient.product_id)
            if product:
                checkout = self.add_to_checkout(
                    metadata=metadata,
                    product_id=ingredient.product_id,
                    quantity=ingredient.quantity,
                    checkout_id=current_checkout_id,
                )
                current_checkout_id = checkout.id
                added_products.append(
                    f"{product.name} (x{ingredient.quantity})"
                )

        if not current_checkout_id:
            raise ValueError("Failed to create checkout")

        checkout = self.get_checkout(current_checkout_id)
        if not checkout:
            raise ValueError("Checkout not found after adding items")

        return checkout, added_products

    # ==================== Address Methods ====================

    def get_saved_addresses(self) -> AddressResults:
        """Get all saved delivery addresses."""
        return AddressResults(addresses=list(self._addresses.values()))

    def get_address(self, address_id: str) -> SavedAddress | None:
        """Get a saved address by ID."""
        return self._addresses.get(address_id)

    def get_default_address(self) -> SavedAddress | None:
        """Get the default delivery address."""
        for address in self._addresses.values():
            if address.is_default:
                return address
        return None

    def get_address_by_label(self, label: str) -> SavedAddress | None:
        """Find an address by label (case-insensitive)."""
        label_lower = label.lower()
        for address in self._addresses.values():
            if label_lower in address.label.lower():
                return address
        return None

    # ==================== Payment Card Methods ====================

    def get_saved_payment_cards(self) -> PaymentCardResults:
        """Get all saved payment cards."""
        return PaymentCardResults(cards=list(self._payment_cards.values()))

    def get_payment_card(self, card_id: str) -> SavedPaymentCard | None:
        """Get a saved payment card by ID."""
        return self._payment_cards.get(card_id)

    def get_payment_card_by_label(self, label: str) -> SavedPaymentCard | None:
        """Find a payment card by label (case-insensitive)."""
        label_lower = label.lower()
        for card in self._payment_cards.values():
            if label_lower in card.label.lower():
                return card
        return None

    # ==================== Checkout Methods ====================

    def _get_line_item(self, product: Product, quantity: int) -> LineItem:
        """Create a line item for a product."""
        if not product.offers or not product.offers.price:
            raise ValueError(f"Product {product.name} does not have a price.")

        unit_price = int(Decimal(product.offers.price) * 100)

        image_url = None
        if isinstance(product.image, list) and product.image:
            first_image = product.image[0]
            if isinstance(first_image, str):
                image_url = first_image
            elif isinstance(first_image, ImageObject):
                image_url = first_image.url

        return LineItem(
            id=uuid4().hex,
            item=Item(
                id=product.product_id,
                price=unit_price,
                title=product.name,
                image_url=AnyUrl(image_url) if image_url else None,
            ),
            quantity=quantity,
            totals=[],
        )

    def add_to_checkout(
        self,
        metadata: UcpMetadata,
        product_id: str,
        quantity: int,
        checkout_id: str | None = None,
    ) -> Checkout:
        """Add a product to the checkout.

        Args:
            metadata: UCP metadata object
            product_id: Product ID to add
            quantity: Quantity to add
            checkout_id: Existing checkout ID (optional)

        Returns:
            Updated checkout object
        """
        product = self.get_product(product_id)
        if not product:
            raise ValueError(f"Product with ID {product_id} not found")

        if not checkout_id:
            checkout_id = str(uuid4())
            checkout_type = get_checkout_type(metadata)
            checkout = checkout_type(
                id=checkout_id,
                ucp=metadata,
                line_items=[],
                currency=DEFAULT_CURRENCY,
                totals=[],
                status="incomplete",
                links=[],
                payment=PaymentResponse(
                    handlers=self._ucp_metadata["payment"]["handlers"]
                ),
            )
        else:
            checkout = self._checkouts.get(checkout_id)
            if not checkout:
                raise ValueError(f"Checkout with ID {checkout_id} not found")

        # Check if product already in cart
        found = False
        for line_item in checkout.line_items:
            if line_item.item.id == product_id:
                line_item.quantity += quantity
                found = True
                break

        if not found:
            order_item = self._get_line_item(product, quantity)
            checkout.line_items.append(order_item)

        self._recalculate_checkout(checkout)
        self._checkouts[checkout_id] = checkout

        return checkout

    def get_checkout(self, checkout_id: str) -> Checkout | None:
        """Get a checkout by ID."""
        return self._checkouts.get(checkout_id)

    def remove_from_checkout(
        self, checkout_id: str, product_id: str
    ) -> Checkout:
        """Remove a product from the checkout."""
        checkout = self.get_checkout(checkout_id)
        if checkout is None:
            raise ValueError(f"Checkout with ID {checkout_id} not found")

        for line_item in checkout.line_items:
            if line_item.item.id == product_id:
                checkout.line_items.remove(line_item)
                break

        self._recalculate_checkout(checkout)
        self._checkouts[checkout_id] = checkout
        return checkout

    def update_checkout(
        self, checkout_id: str, product_id: str, quantity: int
    ) -> Checkout:
        """Update the quantity of a product in checkout."""
        checkout = self.get_checkout(checkout_id)
        if checkout is None:
            raise ValueError(f"Checkout with ID {checkout_id} not found")

        for line_item in checkout.line_items:
            if line_item.item.id == product_id:
                if quantity <= 0:
                    checkout.line_items.remove(line_item)
                else:
                    line_item.quantity = quantity
                break

        self._recalculate_checkout(checkout)
        self._checkouts[checkout_id] = checkout
        return checkout

    def _recalculate_checkout(self, checkout: Checkout) -> None:
        """Recalculate all checkout totals."""
        checkout.status = "incomplete"

        items_base_amount = 0
        items_discount = 0

        for line_item in checkout.line_items:
            item = line_item.item
            unit_price = item.price
            base_amount = unit_price * line_item.quantity
            discount = 0

            line_item.totals = [
                Total(
                    type="items_discount",
                    display_text="Items Discount",
                    amount=discount,
                ),
                Total(
                    type="subtotal",
                    display_text="Subtotal",
                    amount=base_amount - discount,
                ),
                Total(
                    type="total",
                    display_text="Total",
                    amount=base_amount - discount,
                ),
            ]

            items_base_amount += base_amount
            items_discount += discount

        subtotal = items_base_amount - items_discount
        discount = 0

        totals = [
            Total(
                type="items_discount",
                display_text="Items Discount",
                amount=items_discount,
            ),
            Total(
                type="subtotal",
                display_text="Subtotal",
                amount=items_base_amount - items_discount,
            ),
            Total(type="discount", display_text="Discount", amount=discount),
        ]

        final_total = subtotal - discount

        if isinstance(checkout, FulfillmentCheckout) and checkout.fulfillment:
            # Add taxes and shipping
            tax = round(subtotal * DEFAULT_TAX_RATE)
            selected_fulfillment_option = None

            if checkout.fulfillment.root.methods:
                for method in checkout.fulfillment.root.methods:
                    if method.groups:
                        for group in method.groups:
                            if group.selected_option_id:
                                for option in group.options or []:
                                    if option.id == group.selected_option_id:
                                        selected_fulfillment_option = option
                                        break

            if selected_fulfillment_option:
                shipping = 0
                for total in selected_fulfillment_option.totals:
                    if total.type == "total":
                        shipping = total.amount
                        break
                totals.append(
                    Total(
                        type="fulfillment",
                        display_text="Delivery",
                        amount=shipping,
                    )
                )
                totals.append(Total(type="tax", display_text="Tax", amount=tax))
                final_total += shipping + tax

        totals.append(
            Total(type="total", display_text="Total", amount=final_total)
        )
        checkout.totals = totals
        checkout.continue_url = AnyUrl(
            f"https://grock.example.com/checkout?id={checkout.id}"
        )

    def add_delivery_address(
        self, checkout_id: str, address: PostalAddress
    ) -> Checkout:
        """Add a delivery address to the checkout."""
        checkout = self.get_checkout(checkout_id)
        if checkout is None:
            raise ValueError(f"Checkout with ID {checkout_id} not found")

        if isinstance(checkout, FulfillmentCheckout):
            dest_id = f"dest_{uuid4().hex[:8]}"
            destination = FulfillmentDestinationResponse(
                root=ShippingDestinationResponse(
                    id=dest_id, **address.model_dump()
                )
            )

            fulfillment_options = self._get_fulfillment_options()
            selected_option_id = fulfillment_options[0].id

            line_item_ids = [li.item.id for li in checkout.line_items]

            group = FulfillmentGroupResponse(
                id=f"package_{uuid4().hex[:8]}",
                line_item_ids=line_item_ids,
                options=fulfillment_options,
                selected_option_id=selected_option_id,
            )

            method = FulfillmentMethodResponse(
                id=f"method_{uuid4().hex[:8]}",
                type="shipping",
                line_item_ids=line_item_ids,
                destinations=[destination],
                selected_destination_id=dest_id,
                groups=[group],
            )

            checkout.fulfillment = Fulfillment(
                root=FulfillmentResponse(methods=[method])
            )

        self._recalculate_checkout(checkout)
        self._checkouts[checkout_id] = checkout
        return checkout

    def add_saved_address_to_checkout(
        self, checkout_id: str, address_id: str | None = None
    ) -> Checkout:
        """Add a saved address to checkout by ID or use default."""
        if address_id:
            address = self.get_address(address_id)
            if not address:
                address = self.get_address_by_label(address_id)
        else:
            address = self.get_default_address()

        if not address:
            raise ValueError("No address found")

        postal_address = PostalAddress(
            street_address=address.street_address,
            extended_address=address.extended_address or "",
            address_locality=address.address_locality,
            address_region=address.address_region,
            postal_code=address.postal_code,
            address_country=address.address_country,
        )

        return self.add_delivery_address(checkout_id, postal_address)

    def start_payment(self, checkout_id: str) -> Checkout | str:
        """Start the payment process for checkout."""
        checkout = self.get_checkout(checkout_id)
        if checkout is None:
            raise ValueError(f"Checkout with ID {checkout_id} not found")

        if checkout.status == "ready_for_complete":
            return checkout

        messages = []
        if checkout.buyer is None:
            messages.append("Please provide your email address")

        if (
            isinstance(checkout, FulfillmentCheckout)
            and checkout.fulfillment is None
        ):
            messages.append("Please provide a delivery address")

        if messages:
            return "\n".join(messages)

        self._recalculate_checkout(checkout)
        checkout.status = "ready_for_complete"
        self._checkouts[checkout_id] = checkout
        return checkout

    def place_order(self, checkout_id: str) -> Checkout:
        """Place an order and create order confirmation."""
        checkout = self.get_checkout(checkout_id)
        if checkout is None:
            raise ValueError(f"Checkout with ID {checkout_id} not found")

        order_id = f"GRK-{uuid4().hex[:8].upper()}"

        checkout.status = "completed"
        checkout.order = OrderConfirmation(
            id=order_id,
            permalink_url=f"https://grock.example.com/order?id={order_id}",
        )

        self._orders[order_id] = checkout
        del self._checkouts[checkout_id]
        return checkout

    def _get_fulfillment_options(self) -> list[FulfillmentOptionResponse]:
        """Get available delivery options."""
        return [
            FulfillmentOptionResponse(
                id="standard",
                title="Standard Delivery",
                description="Delivery in 2-3 days",
                carrier="Grock Delivery",
                totals=[
                    Total(type="subtotal", display_text="Subtotal", amount=499),
                    Total(type="tax", display_text="Tax", amount=0),
                    Total(type="total", display_text="Total", amount=499),
                ],
            ),
            FulfillmentOptionResponse(
                id="express",
                title="Express Delivery",
                description="Same-day delivery",
                carrier="Grock Express",
                totals=[
                    Total(type="subtotal", display_text="Subtotal", amount=999),
                    Total(type="tax", display_text="Tax", amount=0),
                    Total(type="total", display_text="Total", amount=999),
                ],
            ),
            FulfillmentOptionResponse(
                id="free",
                title="Free Delivery",
                description="Delivery in 4-5 days",
                carrier="Grock Delivery",
                totals=[
                    Total(type="subtotal", display_text="Subtotal", amount=0),
                    Total(type="tax", display_text="Tax", amount=0),
                    Total(type="total", display_text="Total", amount=0),
                ],
            ),
        ]
