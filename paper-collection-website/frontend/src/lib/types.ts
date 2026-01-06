export interface Paper {
  id: number;
  arxiv_id: string;
  title: string;
  authors: string; // JSON string
  abstract: string;
  published_date: string;
  collected_at?: string;
  pdf_url?: string;
  arxiv_url?: string;
  categories: string; // JSON string
  keywords?: string;
}

export interface AvailableDate {
  date: string;
  paper_count: number;
}

export interface DateRange {
  earliest_date: string;
  latest_date: string;
}

export interface PapersResponse {
  papers: Paper[];
  total: number;
  has_more: boolean;
}

export interface Author {
  name: string;
}

export interface Category {
  term: string;
}
