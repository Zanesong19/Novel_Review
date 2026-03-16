import React, { useState, useEffect, useCallback } from 'react';
import { Layout, Typography, Spin, Alert, Button, Space, Drawer } from 'antd';
import { ArrowLeftOutlined, MenuOutlined } from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';
import { FileTree, ContentReader, TocNav, ExportButton } from '../../components';
import { useFiles, useFileContent } from '../../hooks';
import { getProject } from '../../utils/api';
import type { FileNode, TocItem, Project } from '../../types';
import './styles.css';

const { Header, Sider, Content } = Layout;
const { Title, Text } = Typography;

export const ProjectPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [project, setProject] = useState<Project | null>(null);
  const [projectLoading, setProjectLoading] = useState(true);
  const [projectError, setProjectError] = useState<Error | null>(null);

  const { files, loading: filesLoading, error: filesError, fetchFiles } = useFiles();
  const { content, loading: contentLoading, error: contentError, fetchContent } = useFileContent();

  const [selectedKey, setSelectedKey] = useState<string>();
  const [expandedKeys, setExpandedKeys] = useState<string[]>([]);
  const [toc, setToc] = useState<TocItem[]>([]);
  const [activeTocId, setActiveTocId] = useState<string>();
  const [drawerVisible, setDrawerVisible] = useState(false);

  useEffect(() => {
    const fetchProject = async () => {
      if (!id) return;
      try {
        setProjectLoading(true);
        const response = await getProject(parseInt(id));
        setProject(response);
        setProjectError(null);
      } catch (err) {
        setProjectError(err instanceof Error ? err : new Error('获取项目失败'));
      } finally {
        setProjectLoading(false);
      }
    };
    fetchProject();
  }, [id]);

  useEffect(() => {
    if (id) fetchFiles(parseInt(id));
  }, [id, fetchFiles]);

  const handleFileSelect = useCallback((key: string, _node: FileNode) => {
    setSelectedKey(key);
    fetchContent(parseInt(key));
  }, [fetchContent]);

  const handleTocGenerated = useCallback((newToc: TocItem[]) => setToc(newToc), []);
  const handleBack = () => navigate('/');

  const siderContent = (
    <div className="sider-content">
      <div className="sider-header">
        <Title level={5} style={{ margin: 0 }}>{project?.name || '加载中...'}</Title>
        <Text type="secondary" style={{ fontSize: 12 }}>{project?.file_count || 0} 个文件</Text>
      </div>
      {filesError && <Alert message="加载失败" description={filesError.message} type="error" showIcon style={{ margin: 12 }} />}
      <FileTree files={files} loading={filesLoading} selectedKey={selectedKey} onSelect={handleFileSelect} />
    </div>
  );

  if (projectLoading) {
    return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}><Spin size="large" tip="加载项目..." /></div>;
  }

  if (projectError) {
    return <div style={{ padding: 40 }}><Alert message="错误" description={projectError.message} type="error" showIcon action={<Button onClick={handleBack}>返回</Button>} /></div>;
  }

  return (
    <Layout className="project-page">
      <Header className="project-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <Button icon={<ArrowLeftOutlined />} onClick={handleBack}>返回</Button>
          <Title level={4} style={{ margin: 0 }}>{project?.name}</Title>
        </div>
        <Space>
          <Button icon={<MenuOutlined />} onClick={() => setDrawerVisible(true)} className="toc-toggle">目录</Button>
          {project && <ExportButton projectId={project.id} projectName={project.name} />}
        </Space>
      </Header>
      <Layout>
        <Sider width={320} className="file-sider desktop-only" theme="light">{siderContent}</Sider>
        <Content className="content-area">
          {contentError && <Alert message="加载失败" description={contentError.message} type="error" showIcon style={{ margin: 16 }} />}
          <ContentReader content={content} loading={contentLoading} onTocGenerated={handleTocGenerated} />
        </Content>
        <Sider width={260} className="toc-sider desktop-only" theme="light">
          <TocNav toc={toc} activeId={activeTocId} onItemClick={setActiveTocId} />
        </Sider>
      </Layout>
      <Drawer title="文件列表" placement="left" onClose={() => setDrawerVisible(false)} open={drawerVisible} width={320}>
        <FileTree files={files} loading={filesLoading} selectedKey={selectedKey} onSelect={(key, node) => { handleFileSelect(key, node); setDrawerVisible(false); }} />
      </Drawer>
    </Layout>
  );
};

export default ProjectPage;