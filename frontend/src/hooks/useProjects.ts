import { useState, useEffect, useCallback } from 'react';
import { getProjects, refreshIndex } from '../utils/api';
import type { Project } from '../types';

export const useProjects = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const fetchProjects = useCallback(async () => {
    try {
      setLoading(true);
      const response = await getProjects();
      setProjects(response.projects);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err : new Error('获取项目列表失败'));
    } finally {
      setLoading(false);
    }
  }, []);

  const handleRefresh = useCallback(async () => {
    try {
      setRefreshing(true);
      await refreshIndex();
      await fetchProjects();
    } catch (err) {
      setError(err instanceof Error ? err : new Error('刷新失败'));
    } finally {
      setRefreshing(false);
    }
  }, [fetchProjects]);

  useEffect(() => {
    fetchProjects();
  }, [fetchProjects]);

  return { projects, loading, error, refresh: handleRefresh, refreshing };
};

export default useProjects;