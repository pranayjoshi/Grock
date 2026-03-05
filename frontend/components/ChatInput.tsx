'use client';

import { useState, FormEvent } from 'react';
import { cn } from '@/lib/utils';

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [input, setInput] = useState('');

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput('');
    }
  };

  const suggestions = [
    "Show me milk options",
    "I want to make pasta carbonara",
    "Add 2 bananas to cart",
    "Use my home address",
    "What recipes do you have?",
  ];

  return (
    <div className="border-t border-gray-200 bg-white p-4">
      {/* Quick suggestions */}
      <div className="flex flex-wrap gap-2 mb-3">
        {suggestions.map((suggestion) => (
          <button
            key={suggestion}
            onClick={() => !disabled && onSend(suggestion)}
            disabled={disabled}
            className={cn(
              "px-3 py-1 text-sm rounded-full border border-grock-200 text-grock-700",
              "hover:bg-grock-50 hover:border-grock-300 transition-colors",
              disabled && "opacity-50 cursor-not-allowed"
            )}
          >
            {suggestion}
          </button>
        ))}
      </div>

      {/* Input form */}
      <form onSubmit={handleSubmit} className="flex gap-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask Grock about groceries, recipes, or say what you want to cook..."
          disabled={disabled}
          className={cn(
            "flex-1 px-4 py-3 rounded-xl border border-gray-300",
            "focus:outline-none focus:ring-2 focus:ring-grock-500 focus:border-transparent",
            "placeholder:text-gray-400",
            disabled && "bg-gray-100"
          )}
        />
        <button
          type="submit"
          disabled={disabled || !input.trim()}
          className={cn(
            "px-6 py-3 bg-grock-600 text-white rounded-xl font-medium",
            "hover:bg-grock-700 transition-colors",
            "disabled:bg-gray-300 disabled:cursor-not-allowed"
          )}
        >
          Send
        </button>
      </form>
    </div>
  );
}
