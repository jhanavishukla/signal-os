import { useState, useEffect, useCallback } from 'react';

const BOOKMARKS_STORAGE_KEY = 'signalos_bookmarked_signal_ids';

/**
 * Safely reads bookmarked IDs from localStorage
 */
function getInitialBookmarks(): number[] {
  try {
    const raw = localStorage.getItem(BOOKMARKS_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (Array.isArray(parsed)) {
      // Ensure only unique valid numbers
      return Array.from(new Set(parsed.filter((item): item is number => typeof item === 'number' && !isNaN(item))));
    }
    return [];
  } catch (err) {
    console.warn('Unable to read bookmarks from localStorage:', err);
    return [];
  }
}

/**
 * Safely writes bookmarked IDs to localStorage
 */
function saveBookmarks(ids: number[]): void {
  try {
    // Deduplicate IDs
    const uniqueIds = Array.from(new Set(ids));
    localStorage.setItem(BOOKMARKS_STORAGE_KEY, JSON.stringify(uniqueIds));
  } catch (err) {
    console.warn('Unable to persist bookmarks to localStorage:', err);
  }
}

export function useBookmarks(onBookmarkChange?: (isSaved: boolean, id: number) => void) {
  const [bookmarkedIds, setBookmarkedIds] = useState<number[]>(getInitialBookmarks);

  // Sync state across window storage events if user has multiple tabs open
  useEffect(() => {
    const handleStorageChange = (e: StorageEvent) => {
      if (e.key === BOOKMARKS_STORAGE_KEY) {
        setBookmarkedIds(getInitialBookmarks());
      }
    };
    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, []);

  const isBookmarked = useCallback(
    (id: number): boolean => {
      return bookmarkedIds.includes(id);
    },
    [bookmarkedIds]
  );

  const toggleBookmark = useCallback((id: number) => {
    setBookmarkedIds((prev) => {
      const exists = prev.includes(id);
      const next = exists ? prev.filter((item) => item !== id) : [...prev, id];
      saveBookmarks(next);
      if (onBookmarkChange) {
        onBookmarkChange(!exists, id);
      }
      return next;
    });
  }, [onBookmarkChange]);

  return {
    bookmarkedIds,
    isBookmarked,
    toggleBookmark,
  };
}
