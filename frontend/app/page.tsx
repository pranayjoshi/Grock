'use client';

import { useState, useRef, useEffect } from 'react';
import { ChatMessage as ChatMessageType, Checkout, Product, Recipe, SavedAddress, SavedPaymentCard } from '@/types';
import { sendMessage, completePayment } from '@/lib/a2a-client';
import { generateId } from '@/lib/utils';
import ChatMessage from '@/components/ChatMessage';
import ChatInput from '@/components/ChatInput';
import CheckoutPanel from '@/components/CheckoutPanel';
import Header from '@/components/Header';

export default function Home() {
  const [messages, setMessages] = useState<ChatMessageType[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content: "Hi! I'm Grock, your grocery shopping assistant. I can help you:\n\n- Search for products\n- Find recipes and add all ingredients to cart\n- Use your saved addresses for delivery\n\nTry saying \"I want to make spaghetti carbonara\" or \"Show me some milk options\"!",
      timestamp: new Date(),
    },
  ]);
  const [checkout, setCheckout] = useState<Checkout | null>(null);
  const [paymentCards, setPaymentCards] = useState<SavedPaymentCard[]>([]);
  const [selectedCard, setSelectedCard] = useState<SavedPaymentCard | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [contextId] = useState(() => generateId());
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Sync payment cards from chat messages when checkout is ready (handles get_saved_payment_cards responses)
  useEffect(() => {
    if (checkout?.status !== 'ready_for_complete') return;

    const messageWithCards = [...messages].reverse().find(
      (m) => m.data?.payment_cards?.cards?.length
    );
    const cards = messageWithCards?.data?.payment_cards?.cards;
    if (cards?.length) {
      setPaymentCards((prev) => (prev.length === 0 ? cards : prev));
      setSelectedCard((prev) =>
        prev ?? cards.find((c: SavedPaymentCard) => c.is_default) ?? cards[0]
      );
    }
  }, [messages, checkout?.status]);

  const handleSendMessage = async (content: string) => {
    // Add user message
    const userMessage: ChatMessageType = {
      id: generateId(),
      role: 'user',
      content,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await sendMessage(content, contextId);

      // Update checkout if present
      if (response.checkout) {
        setCheckout(response.checkout);
      }

      // Update payment cards when provided (e.g. at payment step)
      if (response.paymentCards?.cards?.length) {
        setPaymentCards(response.paymentCards.cards);
        // Auto-select default card if none selected
        setSelectedCard((prev) => prev ?? response.paymentCards!.cards.find((c) => c.is_default) ?? null);
      }

      // Build assistant message
      let assistantContent = response.text || '';

      // Add info about added products
      if (response.addedProducts && response.addedProducts.length > 0) {
        assistantContent += `\n\nAdded to cart: ${response.addedProducts.join(', ')}`;
      }

      const assistantMessage: ChatMessageType = {
        id: generateId(),
        role: 'assistant',
        content: assistantContent || 'I processed your request.',
        timestamp: new Date(),
        data: {
          checkout: response.checkout,
          product_results: response.productResults,
          recipe_results: response.recipeResults,
          addresses: response.addresses,
          payment_cards: response.paymentCards,
          added_products: response.addedProducts,
        },
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      const errorMessage: ChatMessageType = {
        id: generateId(),
        role: 'assistant',
        content: `Sorry, I encountered an error: ${error instanceof Error ? error.message : 'Unknown error'}. Please try again.`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  // Handle adding a product to cart via button click
  const handleAddToCart = async (product: Product) => {
    await handleSendMessage(`Add ${product.name} to my cart`);
  };

  // Handle adding all recipe ingredients to cart
  const handleAddRecipeToCart = async (recipe: Recipe) => {
    await handleSendMessage(`Add all ingredients for ${recipe.name} to my cart`);
  };

  // Handle selecting a saved address
  const handleSelectAddress = async (address: SavedAddress) => {
    await handleSendMessage(`Use my ${address.label} address for delivery`);
  };

  // Handle selecting a payment card - local only, enables Confirm Purchase button
  const handleSelectCard = (card: SavedPaymentCard) => {
    setSelectedCard(card);
  };

  const handleConfirmPurchase = async () => {
    if (!checkout) return;

    const hasDeliveryDetails =
      checkout.totals.some(
        (t) => t.type === 'fulfillment' || t.display_text === 'Delivery'
      ) ||
      !!checkout.fulfillment?.root?.methods?.[0]?.destinations?.[0]?.root;

    // Require at least a delivery address before confirming
    if (!hasDeliveryDetails) return;

    // Require card selection when payment cards are available
    if (paymentCards.length > 0 && !selectedCard) {
      return; // UI should prevent this, but guard anyway
    }

    setIsLoading(true);
    try {
      // Use selected card or fallback to mock data
      const paymentData = selectedCard
        ? {
            id: selectedCard.card_id,
            handler_id: 'grock_payment_provider',
            type: 'card',
            brand: selectedCard.brand,
            last_digits: selectedCard.last_digits,
            expiry_month: selectedCard.expiry_month,
            expiry_year: selectedCard.expiry_year,
            credential: {
              type: 'token',
              token: selectedCard.credential_token,
            },
          }
        : {
            id: 'mock_payment_' + generateId(),
            handler_id: 'grock_payment_provider',
            type: 'card',
            brand: 'visa',
            last_digits: '4242',
            expiry_month: 12,
            expiry_year: 2028,
            credential: {
              type: 'token',
              token: 'tok_' + generateId(),
            },
          };

      const response = await completePayment(contextId, paymentData);

      if (response.checkout) {
        setCheckout(response.checkout);
      }

      const assistantMessage: ChatMessageType = {
        id: generateId(),
        role: 'assistant',
        content: response.text || 'Your order has been placed successfully!',
        timestamp: new Date(),
        data: {
          checkout: response.checkout,
        },
      };
      setMessages((prev) => [...prev, assistantMessage]);

      // Clear checkout and payment state after successful order
      if (response.checkout?.status === 'completed') {
        setTimeout(() => {
          setCheckout(null);
          setPaymentCards([]);
          setSelectedCard(null);
        }, 3000);
      }
    } catch (error) {
      const errorMessage: ChatMessageType = {
        id: generateId(),
        role: 'assistant',
        content: `Sorry, there was an error processing your payment: ${error instanceof Error ? error.message : 'Unknown error'}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="flex flex-col h-screen">
      <Header />
      
      <div className="flex flex-1 overflow-hidden">
        {/* Chat area */}
        <div className="flex-1 flex flex-col">
          <div className="flex-1 overflow-y-auto p-4 space-y-4 chat-messages">
            {messages.map((message) => (
              <ChatMessage 
                key={message.id} 
                message={message} 
                onAddToCart={handleAddToCart}
                onAddRecipeToCart={handleAddRecipeToCart}
                onSelectAddress={handleSelectAddress}
                onSelectCard={handleSelectCard}
              />
            ))}
            {isLoading && (
              <div className="flex items-center gap-2 text-grock-600">
                <div className="animate-spin rounded-full h-4 w-4 border-2 border-grock-600 border-t-transparent"></div>
                <span>Grock is thinking...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
          
          <ChatInput onSend={handleSendMessage} disabled={isLoading} />
        </div>

        {/* Checkout panel */}
        {checkout && checkout.line_items.length > 0 && (
          <CheckoutPanel 
            checkout={checkout} 
            paymentCards={paymentCards}
            selectedCard={selectedCard}
            onSelectCard={handleSelectCard}
            onConfirmPurchase={handleConfirmPurchase}
            isLoading={isLoading}
          />
        )}
      </div>
    </main>
  );
}
