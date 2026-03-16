import React, { useState } from 'react';
import { Button, message, Tooltip } from 'antd';
import { DownloadOutlined } from '@ant-design/icons';
import { exportProject } from '../../utils/api';

interface ExportButtonProps {
  projectId: number;
  projectName: string;
  disabled?: boolean;
}

export const ExportButton: React.FC<ExportButtonProps> = ({ projectId, projectName, disabled }) => {
  const [loading, setLoading] = useState(false);

  const handleExport = () => {
    setLoading(true);
    const url = exportProject(projectId);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${projectName}.zip`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    message.success(`正在导出 ${projectName}...`);
    setLoading(false);
  };

  return (
    <Tooltip title="导出项目所有文件为 ZIP">
      <Button type="primary" icon={<DownloadOutlined />} onClick={handleExport} loading={loading} disabled={disabled}>
        导出项目
      </Button>
    </Tooltip>
  );
};

export default ExportButton;