import React, { useEffect, useRef } from 'react';
import { Typography, Spin, Empty } from 'antd';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { FileContent, TocItem } from '../../types';
import './styles.css';

const { Title, Text } = Typography;

interface ContentReaderProps {
  content: FileContent | null;
  loading?: boolean;
  onTocGenerated?: (toc: TocItem[]) => void;
}

const generateToc = (content: string): TocItem[] => {
  const headings = content.match(/^#{1,6}\s+.+$/gm) || [];
  return headings.map((heading, index) => {
    const level = heading.match(/^#+/)?.[0].length || 1;
    const text = heading.replace(/^#+\s+/, '');
    return { id: `heading-${index}`, text, level };
  });
};

export const ContentReader: React.FC<ContentReaderProps> = ({ content, loading, onTocGenerated }) => {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (content && content.type === 'md') {
      const toc = generateToc(content.content);
      onTocGenerated?.(toc);
    } else {
      onTocGenerated?.([]);
    }
  }, [content, onTocGenerated]);

  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = 0;
    }
  }, [content?.id]);

  if (loading) {
    return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}><Spin tip="加载内容..." /></div>;
  }

  if (!content) {
    return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}><Empty description="请选择一个文件" /></div>;
  }

  if (content.type === 'md') {
    return (
      <div ref={containerRef} className="content-reader markdown-body">
        <div className="file-header">
          <Title level={4}>{content.name}</Title>
          <Text type="secondary">{content.path}</Text>
        </div>
        <div className="markdown-content">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{content.content}</ReactMarkdown>
        </div>
      </div>
    );
  }

  return (
    <div ref={containerRef} className="content-reader text-body">
      <div className="file-header">
        <Title level={4}>{content.name}</Title>
        <Text type="secondary">{content.path}</Text>
      </div>
      <pre className="text-content">{content.content}</pre>
    </div>
  );
};

export default ContentReader;