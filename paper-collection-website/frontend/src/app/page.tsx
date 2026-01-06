'use client';

import { usePapers } from '@/hooks/usePapers';
import { PaperGrid } from '@/components/paper/PaperGrid';
import { LoadingSpinner } from '@/components/layout/LoadingSpinner';
import { ErrorMessage } from '@/components/layout/ErrorMessage';
import { CalendarSidebar } from '@/components/layout/CalendarSidebar';
import { useEffect, useState } from 'react';

export default function HomePage() {
  const [mounted, setMounted] = useState(false);
  const { papers, loading, error, hasMore, loadMore, refresh } = usePapers();

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="flex">
        <div className="flex-1 max-w-7xl mx-auto">
          <div className="border-b border-border bg-card">
            <div className="container px-4 py-8">
              <h1 className="text-3xl font-bold mb-2">Latest Papers</h1>
              <p className="text-muted-foreground">
                Browse the most recent AI and 3DCG papers from arXiv
              </p>
            </div>
          </div>
          <div className="container px-4 py-16 text-center">
            <div className="inline-flex items-center gap-2">
              <div className="w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin" />
              <span className="text-muted-foreground">Loading...</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (loading && papers.length === 0) {
    return <LoadingSpinner />;
  }

  if (error) {
    return <ErrorMessage message={error} onRetry={refresh} />;
  }

  return (
    <div className="flex">
      <div className="flex-1 max-w-7xl mx-auto">
        <div className="border-b border-border bg-card">
          <div className="container px-4 py-8">
            <h1 className="text-3xl font-bold mb-2">Latest Papers</h1>
              <p className="text-muted-foreground">
              Browse the most recent AI and 3DCG papers from arXiv
            </p>
          </div>
        </div>

        {papers.length === 0 ? (
          <div className="container px-4 py-16 text-center">
            <p className="text-muted-foreground text-lg">
              No papers available yet. Check back soon!
            </p>
          </div>
        ) : (
          <PaperGrid
            papers={papers}
            hasMore={hasMore}
            isLoading={loading}
            onLoadMore={loadMore}
          />
        )}
      </div>

      <CalendarSidebar />
    </div>
  );
}
