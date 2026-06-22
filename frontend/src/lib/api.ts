import type { Category, VendorList, ScraperStatus } from "./types";

async function fetchAPI<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(path, options);
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export const getCategories = () =>
  fetchAPI<Category[]>("/api/categories");

export const getCategory = (slug: string) =>
  fetchAPI<Category>(`/api/categories/${encodeURIComponent(slug)}`);

export const getVendors = (params: {
  category?: string;
  keyword?: string;
  location?: string;
  page?: number;
  page_size?: number;
}) => {
  const query = new URLSearchParams();
  if (params.category) query.set("category", params.category);
  if (params.keyword) query.set("keyword", params.keyword);
  if (params.location) query.set("location", params.location);
  if (params.page) query.set("page", String(params.page));
  if (params.page_size) query.set("page_size", String(params.page_size));
  return fetchAPI<VendorList>(`/api/vendors?${query}`);
};

export function getExportUrl(params: {
  category?: string;
  keyword?: string;
  location?: string;
}) {
  const query = new URLSearchParams();
  if (params.category) query.set("category", params.category);
  if (params.keyword) query.set("keyword", params.keyword);
  if (params.location) query.set("location", params.location);
  return `/api/vendors/export?${query}`;
}

export const getScraperStatus = () =>
  fetchAPI<ScraperStatus>("/api/scraper/status");

export const startScraper = (body?: { cities?: string[]; categories?: string[] }) =>
  fetchAPI<{ message: string; status: ScraperStatus }>("/api/scraper/start", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });

export const stopScraper = () =>
  fetchAPI<{ message: string; status: ScraperStatus }>("/api/scraper/stop", {
    method: "POST",
  });
