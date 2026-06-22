export interface Category {
  id: number;
  name: string;
  slug: string;
  vendor_count: number;
}

export interface Vendor {
  id: number;
  name: string;
  phone: string | null;
  location: string | null;
  category_id: number | null;
  created_at: string | null;
  category: Category | null;
}

export interface VendorList {
  vendors: Vendor[];
  total: number;
  page: number;
  page_size: number;
}

export interface ScraperStatus {
  state: string;
  progress: number;
  total_tasks: number;
  completed_tasks: number;
  vendors_found: number;
  vendors_saved: number;
  vendors_skipped: number;
  errors: string[];
  started_at: string | null;
  finished_at: string | null;
  current_task: string;
}
