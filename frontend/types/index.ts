// Type definitions for Grock grocery shopping chatbot

// Product types
export interface Product {
  product_id: string;
  name: string;
  description?: string;
  category?: string;
  brand?: {
    name: string;
    url?: string;
  };
  offers?: {
    price: string;
    price_currency: string;
    availability?: string;
  };
  image?: string | ImageObject | (string | ImageObject)[];
  nutrition_information?: {
    calories?: string;
    serving_size?: string;
  };
  sku?: string;
  gtin?: string;
}

export interface ImageObject {
  url: string;
  width?: number;
  height?: number;
}

export interface ProductResults {
  results: Product[];
  content: string;
}

// Recipe types
export interface RecipeIngredient {
  product_id: string;
  quantity: number;
  unit?: string;
  notes?: string;
}

export interface Recipe {
  recipe_id: string;
  name: string;
  description?: string;
  cuisine?: string;
  category?: string;
  prep_time_minutes?: number;
  cook_time_minutes?: number;
  servings?: number;
  ingredients: RecipeIngredient[];
  instructions?: string[];
  image?: string;
}

export interface RecipeResults {
  results: Recipe[];
  content: string;
}

// Address types
export interface SavedAddress {
  address_id: string;
  label: string;
  street_address: string;
  extended_address?: string;
  address_locality: string;
  address_region: string;
  postal_code: string;
  address_country: string;
  is_default: boolean;
}

export interface AddressResults {
  addresses: SavedAddress[];
}

// Checkout types
export interface LineItem {
  id: string;
  item: {
    id: string;
    price: number;
    title: string;
    image_url?: string;
  };
  quantity: number;
  totals: Total[];
}

export interface Total {
  type: string;
  display_text: string;
  amount: number;
}

export interface Checkout {
  id: string;
  line_items: LineItem[];
  totals: Total[];
  currency: string;
  status: string;
  continue_url?: string;
  buyer?: {
    email?: string;
  };
  fulfillment?: {
    root?: {
      methods?: FulfillmentMethod[];
    };
  };
  payment?: {
    handlers?: PaymentHandler[];
    selected_instrument_id?: string;
  };
  order?: {
    id: string;
    permalink_url?: string;
  };
}

export interface FulfillmentMethod {
  id: string;
  type: string;
  destinations?: FulfillmentDestination[];
  selected_destination_id?: string;
  groups?: FulfillmentGroup[];
}

export interface FulfillmentDestination {
  root?: {
    id: string;
    street_address?: string;
    address_locality?: string;
    address_region?: string;
    postal_code?: string;
  };
}

export interface FulfillmentGroup {
  id: string;
  options?: FulfillmentOption[];
  selected_option_id?: string;
}

export interface FulfillmentOption {
  id: string;
  title: string;
  description?: string;
  carrier?: string;
  totals: Total[];
}

export interface PaymentHandler {
  id: string;
  type: string;
  name?: string;
}

// Saved payment card (Visa)
export interface SavedPaymentCard {
  card_id: string;
  label: string;
  brand: string;
  last_digits: string;
  expiry_month: number;
  expiry_year: number;
  credential_token: string;
  is_default: boolean;
}

export interface PaymentCardResults {
  cards: SavedPaymentCard[];
}

// Chat message types
export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  data?: {
    checkout?: Checkout;
    product_results?: ProductResults;
    recipe_results?: RecipeResults;
    addresses?: AddressResults;
    payment_cards?: PaymentCardResults;
    added_products?: string[];
  };
}

// A2A types
export interface A2AMessage {
  role: 'user';
  parts: A2APart[];
}

export interface A2APart {
  type: 'text' | 'data';
  text?: string;
  data?: Record<string, unknown>;
}

export interface A2AResponse {
  result?: {
    'a2a.ucp.checkout'?: Checkout;
    'a2a.product_results'?: ProductResults;
    'a2a.recipe_results'?: RecipeResults;
    'a2a.addresses'?: AddressResults;
    added_products?: string[];
    message?: string;
    status?: string;
  };
}
