import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

/**
 * Combines class names using clsx and tailwind-merge
 */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/**
 * Format price from cents to display string
 */
export function formatPrice(cents: number, currency: string = 'USD'): string {
  const dollars = cents / 100;
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
  }).format(dollars);
}

/**
 * Format price from string (e.g., "4.99") to display
 */
export function formatPriceString(price: string, currency: string = 'USD'): string {
  const amount = parseFloat(price);
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
  }).format(amount);
}

/**
 * Generate a unique ID
 */
export function generateId(): string {
  return Math.random().toString(36).substring(2, 15);
}

/**
 * Get image URL from product image field
 */
export function getProductImageUrl(
  image: string | { url: string } | (string | { url: string })[] | undefined
): string | undefined {
  if (!image) return undefined;
  
  if (typeof image === 'string') {
    return image;
  }
  
  if (Array.isArray(image)) {
    const first = image[0];
    if (typeof first === 'string') return first;
    if (first && typeof first === 'object' && 'url' in first) return first.url;
    return undefined;
  }
  
  if (typeof image === 'object' && 'url' in image) {
    return image.url;
  }
  
  return undefined;
}
