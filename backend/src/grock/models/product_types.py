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

"""Product and Recipe data models for Grock Grocery Store."""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class PropertyValue(BaseModel):
    """Corresponds to schema.org/PropertyValue."""

    schema_type: Literal["PropertyValue"] = Field(
        default="PropertyValue", alias="@type"
    )
    name: str | None = None
    value: str | None = None


class ImageObject(BaseModel):
    """Corresponds to schema.org/ImageObject."""

    url: str
    width: int | None = None
    schema_type: Literal["ImageObject"] = Field(
        default="ImageObject", alias="@type"
    )


class Brand(BaseModel):
    """Corresponds to schema.org/Brand."""

    name: str
    schema_type: Literal["Brand"] = Field(default="Brand", alias="@type")


class ItemAvailability(str, Enum):
    """Corresponds to schema.org/ItemAvailability."""

    IN_STOCK = "https://schema.org/InStock"
    OUT_OF_STOCK = "https://schema.org/OutOfStock"
    PREORDER = "https://schema.org/PreOrder"
    BACKORDER = "https://schema.org/BackOrder"
    DISCONTINUED = "https://schema.org/Discontinued"
    LIMITED_AVAILABILITY = "https://schema.org/LimitedAvailability"


class ItemCondition(str, Enum):
    """Corresponds to schema.org/OfferItemCondition."""

    NEW_CONDITION = "https://schema.org/NewCondition"
    REFURBISHED_CONDITION = "https://schema.org/RefurbishedCondition"
    USED_CONDITION = "https://schema.org/UsedCondition"


class Offer(BaseModel):
    """Corresponds to schema.org/Offer."""

    price: str | None = None
    price_currency: str | None = Field(default="USD", alias="priceCurrency")
    schema_type: Literal["Offer"] = Field(default="Offer", alias="@type")
    availability: ItemAvailability | str | None = None
    item_condition: ItemCondition | str | None = Field(
        default=None, alias="itemCondition"
    )


class NutritionInfo(BaseModel):
    """Nutrition information for a product."""

    calories: int | None = None
    protein: str | None = None
    fat: str | None = None
    carbs: str | None = None
    fiber: str | None = None
    sodium: str | None = None


class Product(BaseModel):
    """Grocery product model."""

    schema_type: Literal["Product"] = Field(default="Product", alias="@type")
    product_id: str = Field(alias="productID")
    name: str
    sku: str | None = None
    image: list[str] | list[ImageObject] | None = None
    brand: Brand | None = None
    offers: Offer | None = None
    description: str | None = None
    gtin: str | None = None
    category: str | None = None
    nutrition_info: NutritionInfo | None = Field(
        default=None, alias="nutritionInfo"
    )
    unit_size: str | None = Field(default=None, alias="unitSize")
    is_organic: bool | None = Field(default=False, alias="isOrganic")
    url: str | None = None

    model_config = {"populate_by_name": True}


class ProductResults(BaseModel):
    """Search results container for products."""

    results: list[Product]
    content: str | None = None
    total_count: int | None = None

    def model_post_init(self, __context):
        """Set total count after initialization."""
        if self.total_count is None:
            self.total_count = len(self.results)


class RecipeIngredient(BaseModel):
    """An ingredient required for a recipe."""

    product_id: str = Field(alias="productID")
    name: str
    quantity: int = 1
    notes: str | None = None

    model_config = {"populate_by_name": True}


class Recipe(BaseModel):
    """Recipe model with ingredients and instructions."""

    recipe_id: str = Field(alias="recipeID")
    name: str
    description: str | None = None
    servings: int | None = None
    prep_time: str | None = Field(default=None, alias="prepTime")
    cook_time: str | None = Field(default=None, alias="cookTime")
    difficulty: str | None = None
    cuisine: str | None = None
    category: str | None = None
    image: str | None = None
    ingredients: list[RecipeIngredient] = []
    instructions: list[str] = []

    model_config = {"populate_by_name": True}


class RecipeResults(BaseModel):
    """Search results container for recipes."""

    results: list[Recipe]
    content: str | None = None


class SavedAddress(BaseModel):
    """Saved delivery address model."""

    address_id: str = Field(alias="addressID")
    label: str
    first_name: str = Field(alias="firstName")
    last_name: str = Field(alias="lastName")
    street_address: str = Field(alias="streetAddress")
    extended_address: str | None = Field(default=None, alias="extendedAddress")
    address_locality: str = Field(alias="addressLocality")
    address_region: str = Field(alias="addressRegion")
    postal_code: str = Field(alias="postalCode")
    address_country: str = Field(alias="addressCountry")
    phone: str | None = None
    email: str | None = None
    is_default: bool = Field(default=False, alias="isDefault")

    model_config = {"populate_by_name": True}


class AddressResults(BaseModel):
    """Container for saved addresses."""

    addresses: list[SavedAddress]


class SavedPaymentCard(BaseModel):
    """Saved payment card model (Visa)."""

    card_id: str = Field(alias="cardID")
    label: str
    brand: str = "visa"
    last_digits: str = Field(alias="lastDigits")
    expiry_month: int = Field(alias="expiryMonth")
    expiry_year: int = Field(alias="expiryYear")
    credential_token: str = Field(alias="credentialToken")
    is_default: bool = Field(default=False, alias="isDefault")

    model_config = {"populate_by_name": True}


class PaymentCardResults(BaseModel):
    """Container for saved payment cards."""

    cards: list[SavedPaymentCard]
