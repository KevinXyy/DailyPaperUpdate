'use client';

import { useState } from 'react';
import { Paper } from '@/lib/types';
import { formatAuthors, formatCategories, formatDate, truncateText } from '@/lib/utils';
import { ExternalLink, FileText, ChevronDown, ChevronUp } from 'lucide-react';

interface PaperCardProps {
  paper: Paper;
}

export const PaperCard = ({ paper }: PaperCardProps) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const authors = formatAuthors(paper.authors);
  const categories = formatCategories(paper.categories);

  const shouldTruncate = paper.abstract.length > 300;
  const displayAbstract = isExpanded || !shouldTruncate
    ? paper.abstract
    : truncateText(paper.abstract, 300);

  return (
    <article className="paper-card group bg-card border border-border rounded-lg p-6 hover:shadow-lg transition-all duration-200 hover:border-primary/50">
      {/* Header: Title and Categories */}
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-foreground leading-tight mb-3 group-hover:text-primary transition-colors">
          {paper.title}
        </h3>
        <div className="flex flex-wrap gap-2">
          {categories.map((cat, idx) => (
            <span
              key={idx}
              className="category-badge px-2 py-1 text-xs font-medium bg-primary/10 text-primary rounded-md"
            >
              {cat}
            </span>
          ))}
        </div>
      </div>

      {/* Authors */}
      <div className="text-sm text-muted-foreground mb-3">
        {authors}
      </div>

      {/* Abstract */}
      <div className="text-sm leading-relaxed mb-4">
        <p className={isExpanded ? '' : 'line-clamp-4'}>
          {displayAbstract}
        </p>
        {shouldTruncate && (
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="mt-2 text-primary hover:underline flex items-center gap-1 text-sm font-medium"
          >
            {isExpanded ? (
              <>
                Show less <ChevronUp size={16} />
              </>
            ) : (
              <>
                Show more <ChevronDown size={16} />
              </>
            )}
          </button>
        )}
      </div>

      {/* Footer: Date and Actions */}
      <div className="flex items-center justify-between pt-4 border-t border-border">
        <span className="text-xs text-muted-foreground">
          {formatDate(paper.published_date)}
        </span>
        <div className="flex gap-3">
          {paper.arxiv_url && (
            <a
              href={paper.arxiv_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-xs text-primary hover:underline"
            >
              <ExternalLink size={14} />
              arXiv
            </a>
          )}
          {paper.pdf_url && (
            <a
              href={paper.pdf_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-xs text-primary hover:underline"
            >
              <FileText size={14} />
              PDF
            </a>
          )}
        </div>
      </div>
    </article>
  );
};
