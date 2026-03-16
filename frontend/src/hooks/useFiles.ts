import { useState, useCallback } from 'react';
import { getProjectFiles, getFileContent } from '../utils/api';
import type { FileNode, FileContent } from '../types';

export const useFiles = () => {
  const [files, setFiles] = useState<FileNode[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchFiles = useCallback(async (projectId: number) => {
    try {
      setLoading(true);
      const response = await getProjectFiles(projectId);
      setFiles(response.tree || []);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err : new Error('获取文件列表失败'));
    } finally {
      setLoading(false);
    }
  }, []);

  return { files, loading, error, fetchFiles };
};

export const useFileContent = () => {
  const [content, setContent] = useState<FileContent | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchContent = useCallback(async (fileId: number) => {
    try {
      setLoading(true);
      const response = await getFileContent(fileId);
      setContent(response);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err : new Error('获取文件内容失败'));
    } finally {
      setLoading(false);
    }
  }, []);

  return { content, loading, error, fetchContent };
};

export default useFiles;