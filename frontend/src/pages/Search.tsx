import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { getCategories, getVendors, getExportUrl } from "../lib/api";
import type { Category, VendorList } from "../lib/types";
import { STATES_AND_CITIES, buildLocationParam } from "../lib/locations";
import VendorCard from "../components/VendorCard";
import Breadcrumb from "../components/Breadcrumb";

export default function Search() {
  const [params, setParams] = useSearchParams();
  const keyword  = params.get("keyword")  || "";
  const category = params.get("category") || "";
  const state    = params.get("state")    || "";
  const city     = params.get("city")     || "";
  const page     = Number(params.get("page")) || 1;

  const [categories, setCategories] = useState<Category[]>([]);
  const [result, setResult]         = useState<VendorList | null>(null);
  const [loading, setLoading]       = useState(false);
  const [error, setError]           = useState(false);

  // local form state
  const [lKeyword,  setLKeyword]  = useState(keyword);
  const [lCategory, setLCategory] = useState(category);
  const [lState,    setLState]    = useState(state);
  const [lCity,     setLCity]     = useState(city);

  useEffect(() => {
    getCategories().then(setCategories).catch(() => {});
  }, []);

  // sync local fields when URL params change (e.g. browser back)
  useEffect(() => {
    setLKeyword(keyword);
    setLCategory(category);
    setLState(state);
    setLCity(city);
  }, [keyword, category, state, city]);

  const locationParam = buildLocationParam(state, city);
  const hasFilter = keyword || category || state || city;

  useEffect(() => {
    if (!hasFilter) { setResult(null); return; }
    setLoading(true);
    setError(false);
    getVendors({ keyword, category, location: locationParam, page })
      .then(setResult)
      .catch(() => { setResult(null); setError(true); })
      .finally(() => setLoading(false));
  }, [keyword, category, state, city, page]);

  function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    const next = new URLSearchParams();
    if (lKeyword.trim())  next.set("keyword",  lKeyword.trim());
    if (lCategory)        next.set("category", lCategory);
    if (lState)           next.set("state",    lState);
    if (lCity)            next.set("city",     lCity);
    setParams(next);
  }

  function handleStateChange(s: string) {
    setLState(s);
    setLCity(""); // reset city when state changes
  }

  function goToPage(p: number) {
    const next = new URLSearchParams(params);
    next.set("page", String(p));
    setParams(next);
  }

  const totalPages = result ? Math.ceil(result.total / 20) : 0;
  const exportUrl  = getExportUrl({ keyword, category, location: locationParam });
  const cities     = lState ? (STATES_AND_CITIES[lState] ?? []) : [];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
      <Breadcrumb items={[{ label: "Home", to: "/" }, { label: "Search" }]} />

      <h1 className="font-display text-3xl sm:text-4xl font-bold text-gray-900 mb-6 sm:mb-8">
        Search Vendors
      </h1>

      {/* Filter Form */}
      <form onSubmit={handleSearch} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5 sm:p-6 mb-8">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">

          {/* Keyword */}
          <div>
            <label className="block text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1.5">
              Keyword
            </label>
            <div className="relative">
              <svg className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <input
                type="text"
                value={lKeyword}
                onChange={(e) => setLKeyword(e.target.value)}
                placeholder="Company name..."
                className="w-full pl-9 pr-3 py-2.5 border border-gray-200 rounded-lg text-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:border-primary-400 focus:ring-2 focus:ring-primary-100 transition-all"
              />
            </div>
          </div>

          {/* Category */}
          <div>
            <label className="block text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1.5">
              Category
            </label>
            <select
              value={lCategory}
              onChange={(e) => setLCategory(e.target.value)}
              className="w-full px-3 py-2.5 border border-gray-200 rounded-lg text-sm text-gray-900 focus:outline-none focus:border-primary-400 focus:ring-2 focus:ring-primary-100 transition-all bg-white"
            >
              <option value="">All Categories</option>
              {categories.map((c) => (
                <option key={c.id} value={c.slug}>{c.name}</option>
              ))}
            </select>
          </div>

          {/* State */}
          <div>
            <label className="block text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1.5">
              State
            </label>
            <select
              value={lState}
              onChange={(e) => handleStateChange(e.target.value)}
              className="w-full px-3 py-2.5 border border-gray-200 rounded-lg text-sm text-gray-900 focus:outline-none focus:border-primary-400 focus:ring-2 focus:ring-primary-100 transition-all bg-white"
            >
              <option value="">All States</option>
              {Object.keys(STATES_AND_CITIES).map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>

          {/* City */}
          <div>
            <label className="block text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1.5">
              City
            </label>
            <select
              value={lCity}
              onChange={(e) => setLCity(e.target.value)}
              disabled={!lState}
              className="w-full px-3 py-2.5 border border-gray-200 rounded-lg text-sm text-gray-900 focus:outline-none focus:border-primary-400 focus:ring-2 focus:ring-primary-100 transition-all bg-white disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <option value="">{lState ? "All Cities" : "Select state first"}</option>
              {cities.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex flex-wrap gap-3">
          <button
            type="submit"
            className="px-6 py-2.5 bg-gradient-to-r from-primary-500 to-primary-600 text-white font-semibold rounded-xl hover:from-primary-600 hover:to-primary-700 transition-all shadow-sm text-sm"
          >
            Search
          </button>
          {hasFilter && result && result.total > 0 && (
            <a
              href={exportUrl}
              className="inline-flex items-center gap-2 px-6 py-2.5 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-xl transition-colors shadow-sm text-sm"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
              </svg>
              Download Excel ({result.total})
            </a>
          )}
        </div>
      </form>

      {/* Empty state */}
      {!hasFilter && (
        <div className="text-center py-16">
          <svg className="w-16 h-16 mx-auto text-gray-200 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <p className="text-gray-400 text-lg">Use the filters above to find vendors.</p>
          <p className="text-gray-300 text-sm mt-1">Filter by name, category, state or city.</p>
        </div>
      )}

      {hasFilter && loading && (
        <div className="flex justify-center py-16">
          <div className="w-10 h-10 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin" />
        </div>
      )}

      {hasFilter && !loading && error && (
        <div className="text-center py-16">
          <p className="text-gray-500 text-lg">Unable to search right now.</p>
          <p className="text-gray-400 text-sm mt-1">Make sure the backend is running.</p>
        </div>
      )}

      {hasFilter && !loading && !error && result && (
        <div>
          <p className="text-sm text-gray-500 mb-6">
            <span className="font-semibold text-gray-700">{result.total}</span> vendor{result.total !== 1 ? "s" : ""} found
            {(state || city) && (
              <span className="ml-1">
                in <span className="font-semibold text-gray-700">{city || state}</span>
              </span>
            )}
          </p>

          {result.vendors.length === 0 ? (
            <div className="text-center py-16 bg-white rounded-2xl border border-gray-100">
              <p className="text-gray-400 text-lg">No vendors match your filters.</p>
              <p className="text-gray-300 text-sm mt-1">Try adjusting your search criteria.</p>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
                {result.vendors.map((v) => (
                  <VendorCard key={v.id} vendor={v} />
                ))}
              </div>

              {totalPages > 1 && (
                <div className="flex items-center justify-center gap-2 mt-10">
                  <button
                    onClick={() => goToPage(page - 1)}
                    disabled={page <= 1}
                    className="px-3 py-2 rounded-lg text-sm font-medium border border-gray-200 bg-white text-gray-700 hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  >
                    Previous
                  </button>
                  {Array.from({ length: totalPages }, (_, i) => i + 1)
                    .filter((p) => p === 1 || p === totalPages || Math.abs(p - page) <= 1)
                    .reduce<(number | "...")[]>((acc, p, i, arr) => {
                      if (i > 0 && p - (arr[i - 1] as number) > 1) acc.push("...");
                      acc.push(p);
                      return acc;
                    }, [])
                    .map((p, i) =>
                      p === "..." ? (
                        <span key={`dots-${i}`} className="px-2 text-gray-400">...</span>
                      ) : (
                        <button
                          key={p}
                          onClick={() => goToPage(p as number)}
                          className={`w-10 h-10 rounded-lg text-sm font-medium transition-colors ${
                            p === page
                              ? "bg-primary-600 text-white shadow-sm"
                              : "border border-gray-200 bg-white text-gray-700 hover:bg-gray-50"
                          }`}
                        >
                          {p}
                        </button>
                      )
                    )}
                  <button
                    onClick={() => goToPage(page + 1)}
                    disabled={page >= totalPages}
                    className="px-3 py-2 rounded-lg text-sm font-medium border border-gray-200 bg-white text-gray-700 hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  >
                    Next
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
}
