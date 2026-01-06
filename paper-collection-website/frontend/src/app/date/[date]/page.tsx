'use client';

import { usePapers } from '@/hooks/usePapers';
import { PaperGrid } from '@/components/paper/PaperGrid';
import { LoadingSpinner } from '@/components/layout/LoadingSpinner';
import { ErrorMessage } from '@/components/layout/ErrorMessage';
import { CalendarSidebar } from '@/components/layout/CalendarSidebar';
import { useParams } from 'next/navigation';
import { formatDate } from '@/lib/utils';
import { ArrowLeft } from 'lucide-react';
import Link from 'next/link';
import { useEffect, useState } from 'react';

export default function DatePage() {
  const params = useParams();
  const date = params.date as string;
  const [mounted, setMounted] = useState(false);

  const { papers, loading, error, hasMore, loadMore, refresh } = usePapers({
    date,
  });

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="flex">
        <div className="flex-1 max-w-7xl mx-auto">
          <div className="border-b border-border bg-card">
            <div className="container px-4 py-8">
              <Link
                href="/"
                className="inline-flex items-center gap-2 text-sm text-primary hover:underline mb-4"
              >
                <ArrowLeft size={16} />
                Back to latest
              </Link>
              <h1 className="text-3xl font-bold mb-2">
                Papers from {formatDate(date)}
              </h1>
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
            <Link
              href="/"
              className="inline-flex items-center gap-2 text-sm text-primary hover:underline mb-4"
            >
              <ArrowLeft size={16} />
              Back to latest
            </Link>
            <h1 className="text-3xl font-bold mb-2">
              Papers from {formatDate(date)}
            </h1>
            <p className="text-muted-foreground">
              {papers.length} {papers.length === 1 ? 'paper' : 'papers'} collected on this date
            </p>
          </div>
        </div>

        {papers.length === 0 ? (
          <div className="container px-4 py-16 text-center">
            <p className="text-muted-foreground text-lg">
              No papers found for this date.
            </p>
            <p className="text-muted-foreground text-sm mt-2">
              Try selecting a highlighted date from the calendar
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
