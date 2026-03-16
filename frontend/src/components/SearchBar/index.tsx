import React, { useState, useCallback } from 'react';
import { Input, Select, Spin, List, Typography, Empty, Card } from 'antd';
import { SearchOutlined, FileTextOutlined } from '@ant-design/icons';
import type { SearchResult } from '../../types';

const { Text } = Typography;
const { Search } = Input;

interface SearchBarProps {
  onSearch: (query: string, type: 'filename' | 'content') => void;
  results: SearchResult[];
  loading: boolean;
  onResultClick: (result: SearchResult) => void;
}

const highlightText = (text: string, keyword?: string): React.ReactNode => {
  if (!keyword?.trim()) return text;
  const regex = new RegExp(`(${keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
  const parts = text.split(regex);
  return parts.map((part, i) =>
    part.toLowerCase() === keyword.toLowerCase()
      ? <mark key={i} style={{ backgroundColor: '#ffe58f', padding: '0 2px' }}>{part}</mark>
      : part
  );
};

export const SearchBar: React.FC<SearchBarProps> = ({ onSearch, results, loading, onResultClick }) => {
  const [query, setQuery] = useState('');
  const [searchType, setSearchType] = useState<'filename' | 'content'>('content');

  const handleSearch = useCallback((value: string) => {
    if (value.trim()) {
      onSearch(value.trim(), searchType);
    }
  }, [onSearch, searchType]);

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', gap: 12 }}>
        <Select
          value={searchType}
          onChange={setSearchType}
          style={{ width: 120 }}
          options={[
            { label: '全部内容', value: 'content' },
            { label: '文件名', value: 'filename' },
          ]}
        />
        <Search
          placeholder="搜索文件名或内容..."
          allowClear
          enterButton={<SearchOutlined />}
          size="large"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onSearch={handleSearch}
          loading={loading}
        />
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: 40 }}><Spin tip="搜索中..." /></div>
      ) : results.length > 0 ? (
        <List
          dataSource={results}
          renderItem={(item) => (
            <List.Item>
              <Card hoverable style={{ width: '100%', borderRadius: 8 }} onClick={() => onResultClick(item)}>
                <div style={{ display: 'flex', alignItems: 'flex-start', gap: 12 }}>
                  <FileTextOutlined style={{ fontSize: 20, color: '#1890ff', marginTop: 2 }} />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <Text strong>{highlightText(item.file_name, item.highlight)}</Text>
                    <Text type="secondary" style={{ fontSize: 12, display: 'block', marginBottom: 8 }}>{item.file_path}</Text>
                    {item.snippet && (
                      <Text style={{ fontSize: 13, display: 'block', padding: '8px 12px', background: '#fafafa', borderRadius: 4 }}>
                        {highlightText(item.snippet, item.highlight)}
                      </Text>
                    )}
                  </div>
                </div>
              </Card>
            </List.Item>
          )}
        />
      ) : query.trim() ? (
        <Empty description="未找到匹配结果" style={{ marginTop: 40 }} />
      ) : null}
    </div>
  );
};

export default SearchBar;