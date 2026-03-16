import axios from 'axios';
import type { Project, FileNode, FileContent, SearchResult } from '../types';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
});

// 响应拦截器
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// ========== 项目相关 API ==========

export const getProjects = (): Promise<{ projects: Project[] }> => {
  return api.get('/projects');
};

export const getProject = (id: number): Promise<Project> => {
  return api.get(`/projects/${id}`);
};

export const getProjectFiles = (projectId: number): Promise<{ tree: FileNode[] }> => {
  return api.get(`/projects/${projectId}/files`);
};

// ========== 文件相关 API ==========

export const getFileContent = (fileId: number): Promise<FileContent> => {
  return api.get(`/files/${fileId}`);
};

// ========== 搜索相关 API ==========

export const searchFiles = (params: {
  q: string;
  type?: 'filename' | 'content';
}): Promise<{ results: SearchResult[]; total: number }> => {
  return api.get('/search', { params });
};

// ========== 导出相关 API ==========

export const exportProject = (projectId: number): string => {
  return `/api/export/${projectId}`;
};

// ========== 系统相关 API ==========

export const refreshIndex = (): Promise<{ status: string }> => {
  return api.post('/refresh');
};

export default api;