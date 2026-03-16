// 项目类型
export interface Project {
  id: number;
  name: string;
  path: string;
  file_count: number;
  updated_at: string | null;
}

// 文件树节点类型
export interface FileNode {
  key: string;
  title: string;
  isLeaf?: boolean;
  type?: string;
  file_id?: number;
  children?: FileNode[];
}

// 文件内容类型
export interface FileContent {
  id: number;
  name: string;
  path: string;
  type: string;
  size: number;
  content: string;
}

// 目录项类型
export interface TocItem {
  id: string;
  text: string;
  level: number;
}

// 搜索结果类型
export interface SearchResult {
  file_id: number;
  file_name: string;
  file_path: string;
  snippet?: string;
  highlight?: string;
}