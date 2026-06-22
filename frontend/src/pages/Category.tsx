import { useEffect, useState } from "react";
import { useParams, useSearchParams, Link } from "react-router-dom";
import { getCategory, getVendors, getExportUrl } from "../lib/api";
import type { Category, VendorList } from "../lib/types";
import { STATES_AND_CITIES, buildLocationParam } from "../lib/locations";
import Breadcrumb from "../components/Breadcrumb";
import VendorCard from "../components/VendorCard";

export default function CategoryPage() {
  const { slug } = useParams<{ slug: string }>();
  const [searchParams, setSearchParams] = useSearchParams();

  const page  = Number(searchParams.get("page"))  || 1;
  const state = searchParams.get("state") || "";
  const city  = searchParams.get("city")  || "";

  const [category, setCategory] = useState<Category | null>(null);
  const [result,   setResult]   = useState<VendorList | null>(null);
  const [loading,  setLoading]  = useState(true);
  const [error,    setError]    = useState(false);

  // local filter state (before hitting Search)
  const [lState, setLState] = useState(state);
  const [lCity,  setLCity]  = useState(city);

  useEffect(() => {
    setLState(state);
    setLCity(city);
  }, [state, city]);

  // fetch category info once
  useEffect(() => {
    if (!slug) return;
    setError(false);
    getCategory(slug).then(setCategory).catch(() => setError(true));
  }, [slug]);

  // fetch vendors on page / filter change
  const locationParam = buildLocationParam(state, city);
  useEffect(() => {
    if (!slug) return;
    setLoading(true);
    getVendors({ category: slug, location: locationParam, page, page_size: 24 })
      .then(setResult)
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  }, [slug, state, city, page]);

  function applyFilter() {
    const next = new URLSearchParams();
    if (lState) next.set("state", lState);
    if (lCity)  next.set("city",  lCity);
    next.set("page", "1");
    setSearchParams(next);
  }

  function clearFilter() {
    setLState("");
    setLCity("");
    setSearchParams({ page: "1" });
  }

  function handleStateChange(s: string) {
    setLState(s);
    setLCity("");
  }

  function goToPage(p: number) {
    const next = new URLSearchParams(searchParams);
    next.set("page", String(p));
    setSearchParams(next);
  }

  const totalPages = result ? Math.ceil(result.total / 24) : 0;
  const cities     = lState ? (STATES_AND_CITIES[lState] ?? []) : [];
  const exportUrl  = getExportUrl({ category: slug, location: locationParam });
  const isFiltered = state || city;

  if (error && !category) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 text-center">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Category not found</h2>
        <p className="text-gray-500 mb-6">The category you're looking for doesn't exist.</p>
        <Link to="/" className="text-primary-600 hover:text-primary-700 font-medium">Back to Home</Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
      <Breadcrumb items={[{ label: "Home", to: "/" }, { label: category?.name || "..." }]} />

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4 mb-6">
        <div>
          <h1 className="font-display text-3xl sm:text-4xl font-bold text-gray-900">
            {category?.name || "Loading..."}
          </h1>
          {result && (
            <p className="text-gray-500 text-sm sm:text-base mt-1">
              {result.total} vendor{result.total !== 1 ? "s" : ""}
              {isFiltered && (
                <span className="ml-1">in <span className="font-medium text-gray-700">{city || state}</span></span>
              )}
            </p>
          )}
        </div>

        {slug && (
          <a
            href={exportUrl}
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-xl transition-colors shadow-sm text-sm shrink-0"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            Download Excel
            {result && <span className="opacity-75">({result.total})</span>}
          </a>
        )}
      </div>

      {/* State / City filter bar */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 sm:p-5 mb-6 flex flex-col sm:flex-row gap-3 items-end">
        <div className="flex-1 grid grid-cols-1 sm:grid-cols-2 gap-3">
          {/* State */}
          <div>
            <label className="block text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1.5">
              State
            </label>
            <select
              value={lState}
              onChange={(e) => handleStateChange(e.target.value)}
              className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm text-gray-900 focus:outline-none focus:border-primary-400 focus:ring-2 focus:ring-primary-100 bg-white"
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
              className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm text-gray-900 focus:outline-none focus:border-primary-400 focus:ring-2 focus:ring-primary-100 bg-white disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <option value="">{lState ? "All Cities" : "Select state first"}</option>
              {cities.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex gap-2 shrink-0">
          <button
            onClick={applyFilter}
            className="px-5 py-2 bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg text-sm transition-colors"
          >
            Filter
          </button>
          {isFiltered && (
            <button
              onClick={clearFilter}
              className="px-4 py-2 border border-gray-200 bg-white hover:bg-gray-50 text-gray-600 font-medium rounded-lg text-sm transition-colors"
            >
              Clear
            </button>
          )}
        </div>
      </div>

      {/* Vendor Grid */}
      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-10 h-10 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin" />
        </div>
      ) : result?.vendors.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-2xl border border-gray-100">
          <p className="text-gray-400 text-lg">No vendors found{isFiltered ? ` in ${city || state}` : ""}.</p>
          {isFiltered && (
            <button onClick={clearFilter} className="mt-3 text-sm text-primary-600 hover:underline">
              Clear filter
            </button>
          )}
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {result?.vendors.map((v) => (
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
  );
}
