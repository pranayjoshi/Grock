import { SavedPaymentCard } from '@/types';
import { cn } from '@/lib/utils';

interface PaymentCardProps {
  card: SavedPaymentCard;
  isSelected?: boolean;
  onSelectCard?: (card: SavedPaymentCard) => void;
}

export default function PaymentCard({ card, isSelected, onSelectCard }: PaymentCardProps) {
  return (
    <div
      className={cn(
        "bg-gray-50 rounded-lg p-3 flex items-start gap-3 transition-colors",
        isSelected && "ring-2 ring-grock-500 bg-grock-50",
        onSelectCard && "cursor-pointer hover:bg-gray-100"
      )}
      onClick={() => onSelectCard?.(card)}
    >
      <div className="w-10 h-10 bg-gradient-to-br from-grock-100 to-grock-200 rounded-lg flex items-center justify-center flex-shrink-0">
        <svg className="w-6 h-6 text-grock-600" viewBox="0 0 24 24" fill="currentColor">
          <path d="M20 4H4c-1.11 0-1.99.89-1.99 2L2 18c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V6c0-1.11-.89-2-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z" />
        </svg>
      </div>

      <div className="flex-1">
        <div className="flex items-center gap-2">
          <span className="font-medium text-gray-900">{card.label}</span>
          {card.is_default && (
            <span className="px-2 py-0.5 bg-grock-100 text-grock-700 text-xs rounded-full">
              Default
            </span>
          )}
        </div>
        <p className="text-sm text-gray-600 mt-0.5">
          Visa •••• {card.last_digits}
        </p>
        <p className="text-sm text-gray-500">
          Expires {card.expiry_month}/{card.expiry_year}
        </p>

        {onSelectCard && (
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              onSelectCard(card);
            }}
            className="mt-2 px-3 py-1 bg-grock-600 text-white text-xs font-medium rounded-full hover:bg-grock-700 transition-colors"
          >
            Use This Card
          </button>
        )}
      </div>
    </div>
  );
}
