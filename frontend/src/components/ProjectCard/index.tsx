import React from 'react';
import { Card, Typography, Space } from 'antd';
import { FolderOutlined, FileTextOutlined, ClockCircleOutlined } from '@ant-design/icons';
import type { Project } from '../../types';

const { Text, Title } = Typography;

interface ProjectCardProps {
  project: Project;
  onClick: (project: Project) => void;
}

export const ProjectCard: React.FC<ProjectCardProps> = ({ project, onClick }) => {
  const formatDate = (dateString: string | null) => {
    if (!dateString) return '未知';
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    });
  };

  return (
    <Card
      hoverable
      onClick={() => onClick(project)}
      style={{ height: '100%', borderRadius: 8 }}
    >
      <Space direction="vertical" size="middle" style={{ width: '100%' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <FolderOutlined style={{ fontSize: 32, color: '#1890ff' }} />
          <Title level={4} style={{ margin: 0 }} ellipsis>
            {project.name}
          </Title>
        </div>
        <Space size="large">
          <Space>
            <FileTextOutlined style={{ color: '#8c8c8c' }} />
            <Text type="secondary">{project.file_count} 个文件</Text>
          </Space>
          <Space>
            <ClockCircleOutlined style={{ color: '#8c8c8c' }} />
            <Text type="secondary">{formatDate(project.updated_at)}</Text>
          </Space>
        </Space>
        <Text type="secondary" style={{ fontSize: 12 }} ellipsis>
          {project.path}
        </Text>
      </Space>
    </Card>
  );
};

export default ProjectCard;