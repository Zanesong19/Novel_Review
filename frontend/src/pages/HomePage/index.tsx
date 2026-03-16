import React, { useState } from 'react';
import { Layout, Typography, Row, Col, Spin, Alert, Button, Input, Space, Empty } from 'antd';
import { ReloadOutlined, SearchOutlined, BookOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { ProjectCard } from '../../components';
import { useProjects } from '../../hooks';
import type { Project } from '../../types';

const { Header, Content } = Layout;
const { Title, Text } = Typography;
const { Search } = Input;

export const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const { projects, loading, error, refresh, refreshing } = useProjects();
  const [searchQuery, setSearchQuery] = useState('');

  const handleProjectClick = (project: Project) => {
    navigate(`/projects/${project.id}`);
  };

  const handleSearch = (value: string) => {
    if (value.trim()) {
      navigate(`/search?q=${encodeURIComponent(value.trim())}`);
    }
  };

  const filteredProjects = projects.filter((project) =>
    project.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (loading) {
    return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}><Spin size="large" tip="加载中..." /></div>;
  }

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ background: '#fff', padding: '0 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', boxShadow: '0 2px 8px rgba(0,0,0,0.06)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <BookOutlined style={{ fontSize: 24, color: '#1890ff' }} />
          <Title level={3} style={{ margin: 0 }}>小说内容查看系统</Title>
        </div>
        <Space>
          <Search placeholder="搜索..." allowClear onSearch={handleSearch} style={{ width: 300 }} enterButton />
          <Button icon={<ReloadOutlined />} onClick={refresh} loading={refreshing}>刷新</Button>
        </Space>
      </Header>

      <Content style={{ padding: 24, background: '#f5f5f5' }}>
        {error && <Alert message="错误" description={error.message} type="error" showIcon style={{ marginBottom: 24 }} />}
        <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <Title level={4} style={{ margin: 0 }}>我的项目</Title>
            <Text type="secondary">共 {filteredProjects.length} 个项目</Text>
          </div>
          <Input placeholder="筛选项目..." allowClear value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} style={{ width: 200 }} />
        </div>
        {filteredProjects.length === 0 ? (
          <Empty description={searchQuery ? "未找到匹配的项目" : "暂无项目"} style={{ marginTop: 60 }} />
        ) : (
          <Row gutter={[24, 24]}>
            {filteredProjects.map((project) => (
              <Col xs={24} sm={12} md={8} lg={6} key={project.id}>
                <ProjectCard project={project} onClick={handleProjectClick} />
              </Col>
            ))}
          </Row>
        )}
      </Content>
    </Layout>
  );
};

export default HomePage;