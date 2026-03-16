import React, { useEffect } from 'react';
import { Layout, Typography, Alert, message } from 'antd';
import { ArrowLeftOutlined, BookOutlined } from '@ant-design/icons';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { SearchBar } from '../../components';
import { useSearch } from '../../hooks';
import type { SearchResult } from '../../types';

const { Header, Content } = Layout;
const { Title } = Typography;

export const SearchPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const query = searchParams.get('q') || '';
  const type = (searchParams.get('type') as 'filename' | 'content') || 'content';
  const { results, loading, error, search } = useSearch(300);

  useEffect(() => {
    if (query) search(query, type);
  }, [query, type, search]);

  const handleSearch = (newQuery: string, newType: 'filename' | 'content') => {
    if (newQuery) navigate(`/search?q=${encodeURIComponent(newQuery)}&type=${newType}`);
  };

  const handleResultClick = (result: SearchResult) => {
    message.info(`打开文件: ${result.file_name}`);
  };

  const handleBack = () => navigate('/');

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ background: '#fff', padding: '0 24px', display: 'flex', alignItems: 'center', gap: 16, boxShadow: '0 2px 8px rgba(0,0,0,0.06)' }}>
        <div onClick={handleBack} style={{ cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 12 }}>
          <BookOutlined style={{ fontSize: 24, color: '#1890ff' }} />
          <Title level={4} style={{ margin: 0 }}>小说内容查看系统</Title>
        </div>
      </Header>
      <Content style={{ padding: 24, background: '#f5f5f5', maxWidth: 1200, margin: '0 auto', width: '100%' }}>
        <div style={{ marginBottom: 24, display: 'flex', alignItems: 'center', gap: 16 }}>
          <ArrowLeftOutlined onClick={handleBack} style={{ fontSize: 20, cursor: 'pointer', color: '#1890ff' }} />
          <Title level={3} style={{ margin: 0 }}>搜索</Title>
        </div>
        {error && <Alert message="错误" description={error.message} type="error" showIcon style={{ marginBottom: 24 }} />}
        <SearchBar onSearch={handleSearch} results={results} loading={loading} onResultClick={handleResultClick} />
      </Content>
    </Layout>
  );
};

export default SearchPage;