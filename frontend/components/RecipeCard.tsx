import { Recipe } from '@/types';

interface RecipeCardProps {
  recipe: Recipe;
  onAddRecipeToCart?: (recipe: Recipe) => void;
}

export default function RecipeCard({ recipe, onAddRecipeToCart }: RecipeCardProps) {
  const totalTime = (recipe.prep_time_minutes || 0) + (recipe.cook_time_minutes || 0);

  return (
    <div className="bg-gray-50 rounded-lg p-4 hover:bg-gray-100 transition-colors">
      <div className="flex items-start justify-between">
        <div>
          <h4 className="font-semibold text-gray-900">{recipe.name}</h4>
          {recipe.cuisine && (
            <p className="text-sm text-grock-600">{recipe.cuisine} Cuisine</p>
          )}
        </div>
        {recipe.category && (
          <span className="px-2 py-1 bg-grock-100 text-grock-700 text-xs rounded-full">
            {recipe.category}
          </span>
        )}
      </div>

      {recipe.description && (
        <p className="text-sm text-gray-600 mt-2 line-clamp-2">{recipe.description}</p>
      )}

      <div className="flex items-center gap-4 mt-3 text-sm text-gray-500">
        {totalTime > 0 && (
          <span className="flex items-center gap-1">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            {totalTime} min
          </span>
        )}
        {recipe.servings && (
          <span className="flex items-center gap-1">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
            </svg>
            {recipe.servings} servings
          </span>
        )}
        <span className="flex items-center gap-1">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
          </svg>
          {recipe.ingredients.length} ingredients
        </span>
      </div>

      {/* Add all ingredients button */}
      {onAddRecipeToCart && (
        <button
          onClick={() => onAddRecipeToCart(recipe)}
          className="mt-3 w-full px-4 py-2 bg-grock-600 text-white text-sm font-medium rounded-lg hover:bg-grock-700 transition-colors flex items-center justify-center gap-2"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m.6 8l-1.5 6h13M9 21a1 1 0 100-2 1 1 0 000 2zm8 0a1 1 0 100-2 1 1 0 000 2z" />
          </svg>
          Add All Ingredients to Cart
        </button>
      )}
    </div>
  );
}
