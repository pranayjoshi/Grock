import { SavedAddress } from '@/types';
import { cn } from '@/lib/utils';

interface AddressCardProps {
  address: SavedAddress;
  onSelectAddress?: (address: SavedAddress) => void;
}

export default function AddressCard({ address, onSelectAddress }: AddressCardProps) {
  return (
    <div 
      className={cn(
        "bg-gray-50 rounded-lg p-3 flex items-start gap-3 transition-colors",
        address.is_default && "ring-2 ring-grock-500",
        onSelectAddress && "cursor-pointer hover:bg-gray-100"
      )}
      onClick={() => onSelectAddress?.(address)}
    >
      <div className="w-8 h-8 bg-grock-100 rounded-full flex items-center justify-center flex-shrink-0">
        {address.label.toLowerCase().includes('home') ? (
          <svg className="w-4 h-4 text-grock-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
          </svg>
        ) : address.label.toLowerCase().includes('work') ? (
          <svg className="w-4 h-4 text-grock-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2 2v2m4 6h.01M5 20h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
          </svg>
        ) : (
          <svg className="w-4 h-4 text-grock-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
        )}
      </div>

      <div className="flex-1">
        <div className="flex items-center gap-2">
          <span className="font-medium text-gray-900">{address.label}</span>
          {address.is_default && (
            <span className="px-2 py-0.5 bg-grock-100 text-grock-700 text-xs rounded-full">
              Default
            </span>
          )}
        </div>
        <p className="text-sm text-gray-600 mt-0.5">
          {address.street_address}
          {address.extended_address && `, ${address.extended_address}`}
        </p>
        <p className="text-sm text-gray-500">
          {address.address_locality}, {address.address_region} {address.postal_code}
        </p>
        
        {/* Use this address button */}
        {onSelectAddress && (
          <button
            onClick={(e) => {
              e.stopPropagation();
              onSelectAddress(address);
            }}
            className="mt-2 px-3 py-1 bg-grock-600 text-white text-xs font-medium rounded-full hover:bg-grock-700 transition-colors"
          >
            Use This Address
          </button>
        )}
      </div>
    </div>
  );
}
