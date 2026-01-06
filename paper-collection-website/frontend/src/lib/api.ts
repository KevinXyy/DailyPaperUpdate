import axios from 'axios';
import { Paper, AvailableDate, DateRange, PapersResponse } from './types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

export const fetchLatestPapers = async (
  skip = 0,
  limit = 20,
  category?: string
): Promise<PapersResponse> => {
  const params: Record<string, any> = { skip, limit };
  if (category) params.category = category;

  const response = await apiClient.get('/api/papers/latest', { params });
  return response.data;
};

export const fetchPapersByDate = async (
  date: string,
  skip = 0,
  limit = 20,
  category?: string
): Promise<PapersResponse> => {
  const params: Record<string, any> = { paper_date: date, skip, limit };
  if (category) params.category = category;

  const response = await apiClient.get('/api/papers/', { params });
  return response.data;
};

export const fetchAvailableDates = async (
  limit = 30
): Promise<AvailableDate[]> => {
  const response = await apiClient.get('/api/dates/', { params: { limit } });
  return response.data;
};

export const fetchDateRange = async (): Promise<DateRange> => {
  const response = await apiClient.get('/api/dates/range');
  return response.data;
};

export const searchPapers = async (
  query: string,
  skip = 0,
  limit = 20
): Promise<PapersResponse> => {
  const response = await apiClient.get('/api/papers/search/results', {
    params: { query, skip, limit }
  });
  return response.data;
};
