import { ChatMessage as ChatMessageType, Product, Recipe, SavedAddress, SavedPaymentCard } from '@/types';
import { cn } from '@/lib/utils';
import ProductCard from './ProductCard';
import RecipeCard from './RecipeCard';
import AddressCard from './AddressCard';
import PaymentCard from './PaymentCard';

interface ChatMessageProps {
  message: ChatMessageType;
  onAddToCart?: (product: Product) => void;
  onAddRecipeToCart?: (recipe: Recipe) => void;
  onSelectAddress?: (address: SavedAddress) => void;
  onSelectCard?: (card: SavedPaymentCard) => void;
}

export default function ChatMessage({ 
  message, 
  onAddToCart, 
  onAddRecipeToCart, 
  onSelectAddress,
  onSelectCard 
}: ChatMessageProps) {
  const isUser = message.role === 'user';

  return (
    <div
      className={cn(
        "flex gap-3",
        isUser ? "flex-row-reverse" : "flex-row"
      )}
    >
      {/* Avatar */}
      <div
        className={cn(
          "w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0",
          isUser ? "bg-grock-600 text-white" : "bg-grock-100"
        )}
      >
        {isUser ? (
          <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
          </svg>
        ) : (
          <span>🥦</span>
        )}
      </div>

      {/* Message content */}
      <div
        className={cn(
          "max-w-[80%] rounded-2xl px-4 py-3",
          isUser
            ? "bg-grock-600 text-white"
            : "bg-white border border-gray-200 shadow-sm text-gray-900"
        )}
      >
        {/* Text content */}
        {message.content && (
          <div className="whitespace-pre-wrap">{message.content}</div>
        )}

        {/* Product results */}
        {message.data?.product_results && message.data.product_results.results.length > 0 && (
          <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
            {message.data.product_results.results.slice(0, 6).map((product) => (
              <ProductCard 
                key={product.product_id} 
                product={product} 
                onAddToCart={onAddToCart}
              />
            ))}
          </div>
        )}

        {/* Recipe results */}
        {message.data?.recipe_results && message.data.recipe_results.results.length > 0 && (
          <div className="mt-4 grid grid-cols-1 gap-3">
            {message.data.recipe_results.results.slice(0, 4).map((recipe) => (
              <RecipeCard 
                key={recipe.recipe_id} 
                recipe={recipe} 
                onAddRecipeToCart={onAddRecipeToCart}
              />
            ))}
          </div>
        )}

        {/* Address results */}
        {message.data?.addresses && message.data.addresses.addresses.length > 0 && (
          <div className="mt-4 grid grid-cols-1 gap-2">
            {message.data.addresses.addresses.map((address) => (
              <AddressCard 
                key={address.address_id} 
                address={address} 
                onSelectAddress={onSelectAddress}
              />
            ))}
          </div>
        )}

        {/* Payment card results */}
        {message.data?.payment_cards && message.data.payment_cards.cards?.length > 0 && (
          <div className="mt-4 grid grid-cols-1 gap-2">
            {message.data.payment_cards.cards.map((card) => (
              <PaymentCard 
                key={card.card_id} 
                card={card} 
                onSelectCard={onSelectCard}
              />
            ))}
          </div>
        )}

        {/* Order confirmation */}
        {message.data?.checkout?.order && (
          <div className="mt-4 p-4 bg-grock-50 rounded-xl border border-grock-200">
            <div className="flex items-center gap-2 text-grock-700">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              <span className="font-semibold">Order Confirmed!</span>
            </div>
            <p className="text-sm text-gray-600 mt-1">
              Order ID: {message.data.checkout.order.id}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
