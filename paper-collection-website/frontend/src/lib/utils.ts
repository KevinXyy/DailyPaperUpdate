import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatAuthors(authorsJson: string): string {
  try {
    const authors = JSON.parse(authorsJson);
    if (Array.isArray(authors)) {
      if (authors.length <= 3) {
        return authors.join(', ');
      }
      return `${authors.slice(0, 3).join(', ')} et al.`;
    }
    return authorsJson;
  } catch {
    return authorsJson;
  }
}

export function formatCategories(categoriesJson: string): string[] {
  try {
    const categories = JSON.parse(categoriesJson);
    if (Array.isArray(categories)) {
      return categories;
    }
    return [categoriesJson];
  } catch {
    return [categoriesJson];
  }
}

export function formatDate(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  });
}

export function truncateText(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
}
