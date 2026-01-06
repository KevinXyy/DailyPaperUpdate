'use client';

import { useState, useEffect, useMemo } from 'react';
import DatePicker from 'react-datepicker';
import 'react-datepicker/dist/react-datepicker.css';
import { useDates } from '@/hooks/useDates';
import { useRouter } from 'next/navigation';
import { Calendar } from 'lucide-react';

export const CalendarSidebar = () => {
  const [selectedDate, setSelectedDate] = useState<Date | null>(null);
  const { dates, loading } = useDates(90);
  const router = useRouter();

  // Create a Set of available dates for quick lookup
  const availableDateStrings = useMemo(() => {
    return new Set(dates.map(d => d.date));
  }, [dates]);

  // Convert available dates to Date objects for highlighting
  const highlightDates = dates.map(d => new Date(d.date + 'T00:00:00'));

  const handleDateSelect = (date: Date | null) => {
    if (!date) return;

    // Convert to ISO date string (YYYY-MM-DD)
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const dateStr = `${year}-${month}-${day}`;

    // Only navigate if this date has papers
    if (availableDateStrings.has(dateStr)) {
      setSelectedDate(date);
      router.push(`/date/${dateStr}`);
    }
  };

  // Custom day class to highlight available dates
  const getDayClassName = (date: Date) => {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const dateStr = `${year}-${month}-${day}`;

    if (availableDateStrings.has(dateStr)) {
      return 'available-date';
    }
    return '';
  };

  return (
    <aside className="calendar-sidebar bg-card border-l border-border p-6 w-80 h-fit sticky top-4">
      <div className="flex items-center gap-2 mb-4">
        <Calendar size={20} className="text-primary" />
        <h2 className="text-lg font-semibold">Browse by Date</h2>
      </div>

      <div className="calendar-wrapper">
        <DatePicker
          selected={selectedDate}
          onChange={handleDateSelect}
          highlightDates={highlightDates}
          inline
          maxDate={new Date()}
          calendarClassName="custom-calendar"
          dayClassName={getDayClassName}
        />
      </div>

      {loading && (
        <div className="mt-4 text-sm text-muted-foreground text-center">
          Loading available dates...
        </div>
      )}

      <div className="mt-4 text-xs text-muted-foreground">
        <p>🟢 Dates with papers (clickable)</p>
        <p className="mt-1">⚪ Empty dates</p>
        <p className="mt-1">Total: {dates.length} collection{dates.length !== 1 ? 's' : ''}</p>
      </div>

      <button
        onClick={() => {
          setSelectedDate(null);
          router.push('/');
        }}
        className="mt-4 w-full px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90 transition-colors text-sm font-medium"
      >
        View Latest Papers
      </button>

      <style jsx>{`
        .available-date {
          background-color: hsl(var(--primary) / 0.2) !important;
          border-radius: 50%;
          font-weight: bold;
          cursor: pointer;
        }
        .available-date:hover {
          background-color: hsl(var(--primary) / 0.4) !important;
        }
      `}</style>
    </aside>
  );
};
