import type { Vendor } from "../lib/types";
import LocationLink from "./LocationLink";

export default function VendorCard({ vendor }: { vendor: Vendor }) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 hover:border-primary-200 shadow-sm hover:shadow-md transition-all duration-200 p-5 flex flex-col gap-3">
      <div>
        <h3 className="text-base font-semibold text-gray-900 leading-snug">
          {vendor.name}
        </h3>
        {vendor.category && (
          <span className="inline-block mt-1 text-xs text-primary-600 bg-primary-50 px-2 py-0.5 rounded-full">
            {vendor.category.name}
          </span>
        )}
      </div>

      <div className="flex flex-col gap-2 mt-auto">
        {vendor.phone ? (
          <a
            href={`tel:${vendor.phone}`}
            className="flex items-center gap-2 text-sm font-medium text-gray-700 hover:text-primary-600 transition-colors"
          >
            <svg className="w-4 h-4 shrink-0 text-primary-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
            </svg>
            {vendor.phone}
          </a>
        ) : (
          <span className="text-sm text-gray-300 italic">No phone</span>
        )}

        {vendor.location && (
          <LocationLink location={vendor.location} className="text-sm" />
        )}
      </div>
    </div>
  );
}
