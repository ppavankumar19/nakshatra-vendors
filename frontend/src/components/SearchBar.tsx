import { useState, useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

interface SearchBarProps {
  large?: boolean;
}

export default function SearchBar({ large }: SearchBarProps) {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [keyword, setKeyword] = useState(params.get("keyword") || "");

  useEffect(() => {
    setKeyword(params.get("keyword") || "");
  }, [params]);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = keyword.trim();
    if (trimmed) {
      navigate(`/search?keyword=${encodeURIComponent(trimmed)}`);
    } else {
      navigate("/search");
    }
  }

  return (
    <form onSubmit={handleSubmit} className="w-full max-w-2xl mx-auto">
      <div className={`relative flex items-center ${large ? "shadow-xl shadow-primary-500/10" : "shadow-md shadow-gray-200/60"} rounded-2xl overflow-hidden bg-white border border-gray-200 focus-within:border-primary-400 focus-within:ring-2 focus-within:ring-primary-100 transition-all`}>
        {/* Search icon */}
        <div className="pl-4 sm:pl-5 text-gray-400">
          <svg className={`${large ? "w-6 h-6" : "w-5 h-5"}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </div>
        <input
          type="text"
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          placeholder="Search vendors, services, or locations..."
          className={`flex-1 bg-transparent border-none outline-none ${large ? "px-4 py-4 sm:py-5 text-base sm:text-lg" : "px-3 py-3 sm:py-3.5 text-sm sm:text-base"} text-gray-900 placeholder-gray-400`}
        />
        <button
          type="submit"
          className={`${large ? "mr-2 px-5 sm:px-8 py-2.5 sm:py-3 text-sm sm:text-base" : "mr-1.5 px-4 sm:px-6 py-2 sm:py-2.5 text-sm"} bg-gradient-to-r from-primary-500 to-primary-600 text-white font-semibold rounded-xl hover:from-primary-600 hover:to-primary-700 active:scale-[0.98] transition-all shadow-sm`}
        >
          Search
        </button>
      </div>
    </form>
  );
}
