import { Product } from '@/types';
import { formatPriceString, getProductImageUrl } from '@/lib/utils';

interface ProductCardProps {
  product: Product;
  onAddToCart?: (product: Product) => void;
}

export default function ProductCard({ product, onAddToCart }: ProductCardProps) {
  const imageUrl = getProductImageUrl(product.image);

  return (
    <div className="bg-gray-50 rounded-lg p-3 flex gap-3 hover:bg-gray-100 transition-colors">
      {/* Product image */}
      <div className="w-16 h-16 bg-white rounded-lg flex items-center justify-center flex-shrink-0 overflow-hidden">
        {imageUrl ? (
          <img
            src={imageUrl}
            alt={product.name}
            className="w-full h-full object-cover"
          />
        ) : (
          <span className="text-2xl">🛒</span>
        )}
      </div>

      {/* Product info */}
      <div className="flex-1 min-w-0">
        <h4 className="font-medium text-gray-900 truncate">{product.name}</h4>
        {product.brand && (
          <p className="text-xs text-gray-500">{product.brand.name}</p>
        )}
        {product.offers?.price && (
          <p className="text-sm font-semibold text-grock-600 mt-1">
            {formatPriceString(product.offers.price, product.offers.price_currency)}
          </p>
        )}
        
        {/* Add to Cart button */}
        {onAddToCart && (
          <button
            onClick={() => onAddToCart(product)}
            className="mt-2 px-3 py-1 bg-grock-600 text-white text-xs font-medium rounded-full hover:bg-grock-700 transition-colors"
          >
            Add to Cart
          </button>
        )}
      </div>
    </div>
  );
}
