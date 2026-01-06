'use client';

import { PaperCard } from './PaperCard';
import { Paper } from '@/lib/types';

interface PaperGridProps {
  papers: Paper[];
  hasMore?: boolean;
  isLoading?: boolean;
  onLoadMore?: () => void;
}

export const PaperGrid = ({ papers, hasMore, isLoading, onLoadMore }: PaperGridProps) => {
  return (
    <div className="w-full px-4 py-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
        {papers.map((paper) => (
          <PaperCard key={paper.id} paper={paper} />
        ))}
      </div>

      {/* Infinite scroll trigger */}
      {hasMore && (
        <div className="py-8 text-center">
          {isLoading ? (
            <div className="inline-flex items-center gap-2 text-muted-foreground">
              <div className="w-4 h-4 border-2 border-primary border-t-transparent rounded-full animate-spin" />
              Loading more papers...
            </div>
          ) : (
            <button
              onClick={onLoadMore}
              className="px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90 transition-colors"
            >
              Load More
            </button>
          )}
        </div>
      )}

      {!hasMore && papers.length > 0 && (
        <div className="py-8 text-center text-sm text-muted-foreground">
          No more papers to load
        </div>
      )}
    </div>
  );
};
