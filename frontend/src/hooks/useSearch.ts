import { useState, useCallback, useRef, useEffect } from 'react';
import { searchFiles } from '../utils/api';
import type { SearchResult } from '../types';

export const useSearch = (debounceMs: number = 300) => {
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const debounceTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const performSearch = useCallback(async (query: string, type?: 'filename' | 'content') => {
    if (!query.trim()) {
      setResults([]);
      return;
    }

    try {
      setLoading(true);
      const response = await searchFiles({ q: query, type: type || 'content' });
      setResults(response.results);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err : new Error('搜索失败'));
    } finally {
      setLoading(false);
    }
  }, []);

  const search = useCallback((query: string, type?: 'filename' | 'content') => {
    if (debounceTimer.current) {
      clearTimeout(debounceTimer.current);
    }
    debounceTimer.current = setTimeout(() => {
      performSearch(query, type);
    }, debounceMs);
  }, [debounceMs, performSearch]);

  const clear = useCallback(() => {
    setResults([]);
    setError(null);
  }, []);

  useEffect(() => {
    return () => {
      if (debounceTimer.current) {
        clearTimeout(debounceTimer.current);
      }
    };
  }, []);

  return { results, loading, error, search, clear };
};

export default useSearch;