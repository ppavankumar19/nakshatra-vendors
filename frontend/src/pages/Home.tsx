import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getCategories } from "../lib/api";
import type { Category } from "../lib/types";
import SearchBar from "../components/SearchBar";

const CATEGORY_ICONS: Record<string, string> = {
  "astrology-vaasthu": "https://img.icons8.com/color/96/crystal-ball.png",
  purohith: "https://img.icons8.com/color/96/prayer.png",
  "function-halls": "https://img.icons8.com/color/96/monument.png",
  catering: "https://img.icons8.com/color/96/restaurant.png",
  "printing-press": "https://img.icons8.com/color/96/print.png",
  "photography-videography": "https://img.icons8.com/color/96/camera.png",
  "tent-house-dj": "https://img.icons8.com/color/96/circus-tent.png",
  "beauty-parlour": "https://img.icons8.com/color/96/lipstick.png",
  boutique: "https://img.icons8.com/color/96/dress.png",
  "flower-decor": "https://img.icons8.com/color/96/flower.png",
  mehendi: "https://img.icons8.com/color/96/hand.png",
  "pooja-stores": "https://img.icons8.com/color/96/candle.png",
  "event-managers": "https://img.icons8.com/color/96/confetti.png",
  "tours-travels": "https://img.icons8.com/color/96/bus.png",
  "skill-hub": "https://img.icons8.com/color/96/training.png",
  "singers-musicians": "https://img.icons8.com/color/96/musical-notes.png",
  "classical-dance": "https://img.icons8.com/color/96/dancing.png",
};

const CATEGORY_EMOJI: Record<string, string> = {
  "astrology-vaasthu": "🔮",
  purohith: "🙏",
  "function-halls": "🏛️",
  catering: "🍽️",
  "printing-press": "🖨️",
  "photography-videography": "📸",
  "tent-house-dj": "🎪",
  "beauty-parlour": "💄",
  boutique: "👗",
  "flower-decor": "🌸",
  mehendi: "✋",
  "pooja-stores": "🪔",
  "event-managers": "🎉",
  "tours-travels": "🚌",
  "skill-hub": "📚",
  "singers-musicians": "🎵",
  "classical-dance": "💃",
};

export default function Home() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getCategories()
      .then(setCategories)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const totalVendors = categories.reduce((sum, c) => sum + c.vendor_count, 0);

  return (
    <div>
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-primary-600 via-primary-700 to-primary-900 overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <div className="absolute -top-24 -right-24 w-96 h-96 rounded-full bg-accent-400 blur-3xl" />
          <div className="absolute -bottom-32 -left-32 w-96 h-96 rounded-full bg-primary-300 blur-3xl" />
        </div>

        <div className="relative max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-24 lg:py-32 text-center">
          <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl font-bold text-white mb-4 sm:mb-6 leading-tight">
            Find Trusted Vendors
            <br />
            <span className="text-accent-300">for Every Occasion</span>
          </h1>
          <p className="text-base sm:text-lg lg:text-xl text-primary-100 mb-8 sm:mb-12 max-w-2xl mx-auto leading-relaxed">
            Browse categories and connect with the best vendors across Andhra Pradesh & Telangana.
          </p>
          <SearchBar large />
        </div>
      </section>

      {/* Stats Bar */}
      {!loading && categories.length > 0 && (
        <section className="bg-white border-b border-gray-100">
          <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <div className="grid grid-cols-3 gap-4 sm:gap-8 text-center">
              <div>
                <p className="text-2xl sm:text-3xl font-bold text-primary-600">{categories.length}</p>
                <p className="text-xs sm:text-sm text-gray-500 mt-0.5">Categories</p>
              </div>
              <div>
                <p className="text-2xl sm:text-3xl font-bold text-primary-600">{totalVendors}+</p>
                <p className="text-xs sm:text-sm text-gray-500 mt-0.5">Vendors</p>
              </div>
              <div>
                <p className="text-2xl sm:text-3xl font-bold text-primary-600">12</p>
                <p className="text-xs sm:text-sm text-gray-500 mt-0.5">Cities</p>
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Categories Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 sm:py-16 lg:py-20">
        <div className="text-center mb-10 sm:mb-14">
          <h2 className="font-display text-2xl sm:text-3xl lg:text-4xl font-bold text-gray-900">
            Browse Categories
          </h2>
          <p className="text-gray-500 mt-2 sm:mt-3 text-sm sm:text-base">
            Select a category to view vendors and download contact lists
          </p>
        </div>

        {loading ? (
          <div className="flex justify-center py-16">
            <div className="w-10 h-10 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin" />
          </div>
        ) : categories.length === 0 ? (
          <div className="text-center py-16">
            <p className="text-gray-400 text-lg">No categories available.</p>
            <p className="text-gray-400 text-sm mt-1">Make sure the backend is running and seeded.</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3 sm:gap-4 lg:gap-5">
            {categories.map((cat) => (
              <Link
                key={cat.id}
                to={`/categories/${cat.slug}`}
                className="group flex flex-col items-center gap-3 p-5 sm:p-6 rounded-2xl border border-gray-100 bg-white hover:border-primary-200 hover:shadow-lg hover:shadow-primary-500/5 transition-all duration-300"
              >
                <CategoryIcon slug={cat.slug} />
                <div className="text-center">
                  <span className="text-sm sm:text-base font-semibold text-gray-800 group-hover:text-primary-700 transition-colors leading-tight block">
                    {cat.name}
                  </span>
                  <span className="text-xs text-gray-400 mt-1 block">
                    {cat.vendor_count} vendor{cat.vendor_count !== 1 ? "s" : ""}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function CategoryIcon({ slug }: { slug: string }) {
  const src = CATEGORY_ICONS[slug];
  const emoji = CATEGORY_EMOJI[slug] || "📋";

  if (!src) {
    return <span className="text-3xl sm:text-4xl">{emoji}</span>;
  }

  return (
    <img
      src={src}
      alt=""
      className="w-10 h-10 sm:w-12 sm:h-12 object-contain"
      loading="lazy"
      onError={(e) => {
        const el = e.currentTarget;
        const span = document.createElement("span");
        span.className = "text-3xl sm:text-4xl";
        span.textContent = emoji;
        el.replaceWith(span);
      }}
    />
  );
}
