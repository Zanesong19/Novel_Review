import React, { useMemo } from 'react';
import { Tree, Spin, Empty, Typography } from 'antd';
import { FolderOutlined, FileMarkdownOutlined, FileTextOutlined, FileOutlined } from '@ant-design/icons';
import type { TreeProps } from 'antd';
import type { FileNode } from '../../types';

const { Text } = Typography;

interface FileTreeProps {
  files: FileNode[];
  loading?: boolean;
  selectedKey?: string;
  onSelect: (key: string, node: FileNode) => void;
}

const getFileIcon = (node: FileNode) => {
  if (!node.isLeaf) {
    return <FolderOutlined style={{ color: '#faad14' }} />;
  }
  const type = node.type?.toLowerCase();
  switch (type) {
    case 'md':
      return <FileMarkdownOutlined style={{ color: '#1890ff' }} />;
    case 'txt':
      return <FileTextOutlined style={{ color: '#52c41a' }} />;
    default:
      return <FileOutlined style={{ color: '#8c8c8c' }} />;
  }
};

const convertToTreeData = (nodes: FileNode[]): any[] => {
  return nodes.map((node) => ({
    key: node.key,
    title: (
      <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
        {getFileIcon(node)}
        <Text>{node.title}</Text>
      </span>
    ),
    isLeaf: node.isLeaf,
    children: node.children ? convertToTreeData(node.children) : undefined,
  }));
};

const findNode = (nodes: FileNode[], key: string): FileNode | null => {
  for (const node of nodes) {
    if (node.key === key) return node;
    if (node.children) {
      const found = findNode(node.children, key);
      if (found) return found;
    }
  }
  return null;
};

const getAllFolderKeys = (nodes: FileNode[]): string[] => {
  const keys: string[] = [];
  const traverse = (items: FileNode[]) => {
    items.forEach((item) => {
      if (!item.isLeaf) {
        keys.push(item.key);
        if (item.children) traverse(item.children);
      }
    });
  };
  traverse(nodes);
  return keys;
};

export const FileTree: React.FC<FileTreeProps> = ({ files, loading, selectedKey, onSelect }) => {
  const treeData = useMemo(() => convertToTreeData(files), [files]);
  const defaultExpandedKeys = useMemo(() => getAllFolderKeys(files).slice(0, 10), [files]);

  const handleSelect: TreeProps['onSelect'] = (selectedKeys) => {
    if (selectedKeys.length > 0) {
      const key = selectedKeys[0] as string;
      const node = findNode(files, key);
      if (node && node.isLeaf) {
        onSelect(key, node);
      }
    }
  };

  if (loading) {
    return <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}><Spin tip="加载中..." /></div>;
  }

  if (files.length === 0) {
    return <Empty description="暂无文件" style={{ marginTop: 40 }} />;
  }

  return (
    <Tree
      showLine={{ showLeafIcon: false }}
      treeData={treeData}
      selectedKeys={selectedKey ? [selectedKey] : []}
      expandedKeys={defaultExpandedKeys}
      onSelect={handleSelect}
    />
  );
};

export default FileTree;