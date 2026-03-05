'use client';

import { useEffect, useRef } from 'react';
import { Checkout, SavedPaymentCard } from '@/types';
import { formatPrice, cn } from '@/lib/utils';
import PaymentCard from './PaymentCard';

interface CheckoutPanelProps {
  checkout: Checkout;
  paymentCards?: SavedPaymentCard[];
  selectedCard?: SavedPaymentCard | null;
  onSelectCard?: (card: SavedPaymentCard) => void;
  onConfirmPurchase: () => void;
  isLoading: boolean;
}

export default function CheckoutPanel({ 
  checkout, 
  paymentCards = [], 
  selectedCard, 
  onSelectCard, 
  onConfirmPurchase, 
  isLoading 
}: CheckoutPanelProps) {
  const hasDeliveryDetails =
    checkout.totals.some(
      (t) => t.type === 'fulfillment' || t.display_text === 'Delivery'
    ) ||
    !!checkout.fulfillment?.root?.methods?.[0]?.destinations?.[0]?.root;

  const isReadyForPayment =
    checkout.status === 'ready_for_complete' || hasDeliveryDetails;
  const isCompleted = checkout.status === 'completed';
  const total = checkout.totals.find(t => t.type === 'total');
  const confirmSectionRef = useRef<HTMLDivElement>(null);

  // Scroll Confirm Purchase button into view when user selects a card
  useEffect(() => {
    if (selectedCard && isReadyForPayment && confirmSectionRef.current) {
      confirmSectionRef.current.scrollIntoView({ behavior: 'smooth', block: 'end' });
    }
  }, [selectedCard, isReadyForPayment]);

  return (
    <div className="w-80 bg-white border-l border-gray-200 flex flex-col h-full min-h-0">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 bg-grock-50 flex-shrink-0">
        <h2 className="font-semibold text-lg text-grock-800 flex items-center gap-2">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
          </svg>
          Your Cart
        </h2>
        <p className="text-sm text-grock-600">
          {checkout.line_items.length} item{checkout.line_items.length !== 1 ? 's' : ''}
        </p>
      </div>

      {/* Order completed banner */}
      {isCompleted && checkout.order && (
        <div className="p-4 bg-grock-100 border-b border-grock-200">
          <div className="flex items-center gap-2 text-grock-700">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            <span className="font-semibold">Order Placed!</span>
          </div>
          <p className="text-sm text-grock-600 mt-1">
            Order #{checkout.order.id}
          </p>
        </div>
      )}

      {/* Items - scrollable, allows bottom sections to stay visible */}
      <div className="flex-1 min-h-0 overflow-y-auto p-4 space-y-3">
        {checkout.line_items.map((item) => (
          <div key={item.id} className="flex gap-3 pb-3 border-b border-gray-100">
            <div className="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center">
              {item.item.image_url ? (
                <img
                  src={item.item.image_url}
                  alt={item.item.title}
                  className="w-full h-full object-cover rounded-lg"
                />
              ) : (
                <span className="text-xl">🛒</span>
              )}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">
                {item.item.title}
              </p>
              <p className="text-xs text-gray-500">Qty: {item.quantity}</p>
              <p className="text-sm font-semibold text-grock-600">
                {formatPrice(item.item.price * item.quantity, checkout.currency)}
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* Totals */}
      <div className="p-4 border-t border-gray-200 bg-gray-50 flex-shrink-0">
        {checkout.totals.map((t) => (
          <div
            key={t.type}
            className={cn(
              "flex justify-between py-1",
              t.type === 'total' ? "font-semibold text-lg border-t border-gray-200 mt-2 pt-2" : "text-sm text-gray-600"
            )}
          >
            <span>{t.display_text}</span>
            <span>{formatPrice(t.amount, checkout.currency)}</span>
          </div>
        ))}
      </div>

      {/* Delivery info */}
      {checkout.fulfillment?.root?.methods?.[0]?.destinations?.[0]?.root && (
        <div className="p-4 border-t border-gray-200 bg-gray-50 flex-shrink-0">
          <p className="text-sm font-medium text-gray-700">Delivery to:</p>
          <p className="text-sm text-gray-600">
            {checkout.fulfillment.root.methods[0].destinations[0].root.street_address}
          </p>
          <p className="text-sm text-gray-500">
            {checkout.fulfillment.root.methods[0].destinations[0].root.address_locality}, {' '}
            {checkout.fulfillment.root.methods[0].destinations[0].root.address_region} {' '}
            {checkout.fulfillment.root.methods[0].destinations[0].root.postal_code}
          </p>
        </div>
      )}

      {/* Payment card selection */}
      {isReadyForPayment && paymentCards.length > 0 && (
        <div className="p-4 border-t border-gray-200 bg-gray-50 flex-shrink-0">
          <p className="text-sm font-medium text-gray-700 mb-2">Select payment method</p>
          <div className="space-y-2">
            {paymentCards.map((card) => (
              <PaymentCard
                key={card.card_id}
                card={card}
                isSelected={selectedCard?.card_id === card.card_id}
                onSelectCard={onSelectCard}
              />
            ))}
          </div>
        </div>
      )}

      {/* Action button - always visible at bottom */}
      {!isCompleted && (
        <div ref={confirmSectionRef} className="p-4 border-t border-gray-200 bg-white flex-shrink-0">
          {isReadyForPayment ? (
            <button
              onClick={onConfirmPurchase}
              disabled={isLoading || (paymentCards.length > 0 && !selectedCard)}
              className={cn(
                "w-full py-3 px-4 rounded-xl font-semibold text-white",
                "bg-grock-600 hover:bg-grock-700 transition-colors",
                "disabled:bg-gray-400 disabled:cursor-not-allowed",
                "flex items-center justify-center gap-2"
              )}
            >
              {isLoading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
                  Processing...
                </>
              ) : (
                <>
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  {paymentCards.length > 0 && !selectedCard
                    ? 'Select a card to pay'
                    : `Confirm Purchase ${total ? `(${formatPrice(total.amount, checkout.currency)})` : ''}`}
                </>
              )}
            </button>
          ) : (
            <div className="text-center text-sm text-gray-500">
              <p>Add delivery details to proceed</p>
              <p className="text-xs mt-1">
                Try: &quot;Use my home address&quot; or enter new details
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
