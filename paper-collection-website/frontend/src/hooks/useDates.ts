import { useState, useEffect } from 'react';
import { AvailableDate } from '@/lib/types';
import { fetchAvailableDates } from '@/lib/api';

export const useDates = (limit: number = 30) => {
  const [dates, setDates] = useState<AvailableDate[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadDates = async () => {
      setLoading(true);
      setError(null);

      try {
        const data = await fetchAvailableDates(limit);
        setDates(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch dates');
      } finally {
        setLoading(false);
      }
    };

    loadDates();
  }, [limit]);

  return { dates, loading, error };
};
