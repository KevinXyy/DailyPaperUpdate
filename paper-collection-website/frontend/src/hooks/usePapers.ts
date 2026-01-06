import { useState, useEffect, useCallback, useRef } from 'react';
import { Paper } from '@/lib/types';
import { fetchPapersByDate, fetchLatestPapers } from '@/lib/api';

interface UsePapersOptions {
  date?: string;
  category?: string;
  initialLimit?: number;
}

export const usePapers = (options: UsePapersOptions = {}) => {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasMore, setHasMore] = useState(true);
  const [page, setPage] = useState(0);

  // Use ref to track options for proper comparison
  const optionsRef = useRef(options);
  optionsRef.current = options;

  const loadPapers = useCallback(async (reset = false) => {
    if (loading) return;

    setLoading(true);
    setError(null);

    try {
      const currentPage = reset ? 0 : page;
      const skip = currentPage * (optionsRef.current.initialLimit || 20);
      const opts = optionsRef.current;

      const response = opts.date
        ? await fetchPapersByDate(opts.date, skip, opts.initialLimit || 20, opts.category)
        : await fetchLatestPapers(skip, opts.initialLimit || 20, opts.category);

      if (reset) {
        setPapers(response.papers);
        setPage(1);
      } else {
        setPapers(prev => [...prev, ...response.papers]);
        setPage(prev => prev + 1);
      }

      setHasMore(response.has_more);

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch papers');
    } finally {
      setLoading(false);
    }
  }, [loading, page]);

  // Reload when date or category changes
  useEffect(() => {
    setPapers([]);
    setPage(0);
    setHasMore(true);
    loadPapers(true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [options.date, options.category]);

  const loadMore = () => loadPapers(false);
  const refresh = () => loadPapers(true);

  return { papers, loading, error, hasMore, loadMore, refresh };
};
