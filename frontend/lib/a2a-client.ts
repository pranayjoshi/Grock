// A2A Client for communicating with the Grock backend

import type { Checkout, ProductResults, RecipeResults, AddressResults, PaymentCardResults } from '@/types';

const AGENT_URL = process.env.NEXT_PUBLIC_AGENT_URL || 'http://localhost:10998';
const UCP_PROFILE_URL = process.env.NEXT_PUBLIC_UCP_PROFILE_URL || 'http://localhost:3000/profile/ucp.json';

interface ParsedResponse {
  text?: string;
  checkout?: Checkout;
  productResults?: ProductResults;
  recipeResults?: RecipeResults;
  addresses?: AddressResults;
  paymentCards?: PaymentCardResults;
  addedProducts?: string[];
  contextId?: string;
}

/**
 * Send a message to the Grock agent
 */
export async function sendMessage(
  message: string,
  contextId: string
): Promise<ParsedResponse> {
  const response = await fetch(`${AGENT_URL}/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-A2A-Extensions': 'https://ucp.dev/specification/reference?v=2026-01-11',
      'UCP-Agent': `profile="${UCP_PROFILE_URL}"`,
    },
    body: JSON.stringify({
      jsonrpc: '2.0',
      method: 'message/send',
      id: Date.now().toString(),
      params: {
        message: {
          role: 'user',
          parts: [{ type: 'text', text: message }],
          messageId: crypto.randomUUID(),
          kind: 'message',
          contextId: contextId,
        },
        configuration: {
          historyLength: 0,
        },
      },
    }),
  });

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }

  const data = await response.json();
  
  if (data.error) {
    throw new Error(data.error.message || 'Unknown error from agent');
  }

  return parseA2AResponse(data.result);
}

/**
 * Parse the A2A response into usable data
 */
function parseA2AResponse(result: Record<string, unknown>): ParsedResponse {
  const parsed: ParsedResponse = {};

  // Handle both response formats: direct parts or status.message.parts
  const parts = (result.parts || (result.status as Record<string, unknown>)?.message?.parts || []) as Array<{
    type?: string;
    text?: string;
    data?: Record<string, unknown>;
  }>;

  for (const part of parts) {
    if (part.text) {
      parsed.text = (parsed.text || '') + part.text;
    } else if (part.data) {
      // Parse UCP checkout data
      if (part.data['a2a.ucp.checkout']) {
        parsed.checkout = part.data['a2a.ucp.checkout'] as Checkout;
      }
      
      // Parse product results
      if (part.data['a2a.product_results']) {
        parsed.productResults = part.data['a2a.product_results'] as ProductResults;
        if ((parsed.productResults as Record<string, unknown>).content) {
          parsed.text = (parsed.text || '') + (parsed.productResults as Record<string, unknown>).content;
        }
      }
      
      // Parse recipe results
      if (part.data['a2a.recipe_results']) {
        parsed.recipeResults = part.data['a2a.recipe_results'] as RecipeResults;
      }
      
      // Parse address results
      if (part.data['a2a.addresses']) {
        parsed.addresses = part.data['a2a.addresses'] as AddressResults;
      }

      // Parse payment card results
      if (part.data['a2a.payment_cards']) {
        parsed.paymentCards = part.data['a2a.payment_cards'] as PaymentCardResults;
      }
      
      // Parse added products from recipe
      if (part.data['added_products']) {
        parsed.addedProducts = part.data['added_products'] as string[];
      }
      
      // Parse message/status
      if (part.data['message'] && typeof part.data['message'] === 'string') {
        parsed.text = (parsed.text || '') + part.data['message'];
      }
    }
  }

  return parsed;
}

/**
 * Send payment data to complete checkout
 */
export async function completePayment(
  contextId: string,
  paymentData: Record<string, unknown>
): Promise<ParsedResponse> {
  const response = await fetch(`${AGENT_URL}/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-A2A-Extensions': 'https://ucp.dev/specification/reference?v=2026-01-11',
      'UCP-Agent': `profile="${UCP_PROFILE_URL}"`,
    },
    body: JSON.stringify({
      jsonrpc: '2.0',
      method: 'message/send',
      id: Date.now().toString(),
      params: {
        message: {
          role: 'user',
          parts: [
            { type: 'data', data: { 'action': 'complete_checkout' } },
            { 
              type: 'data', 
              data: {
                'a2a.ucp.checkout.payment_data': paymentData,
                'a2a.ucp.checkout.risk_signals': {},
              },
            },
          ],
          messageId: crypto.randomUUID(),
          kind: 'message',
          contextId: contextId,
        },
        configuration: {
          historyLength: 0,
        },
      },
    }),
  });

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }

  const data = await response.json();
  
  if (data.error) {
    throw new Error(data.error.message || 'Unknown error from agent');
  }

  return parseA2AResponse(data.result);
}
