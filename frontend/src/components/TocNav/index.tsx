import React from 'react';
import { Typography, Empty } from 'antd';
import type { TocItem } from '../../types';

const { Text } = Typography;

interface TocNavProps {
  toc: TocItem[];
  activeId?: string;
  onItemClick?: (id: string) => void;
}

export const TocNav: React.FC<TocNavProps> = ({ toc, activeId, onItemClick }) => {
  const handleClick = (id: string) => {
    const element = document.getElementById(id);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
      onItemClick?.(id);
    }
  };

  if (toc.length === 0) {
    return <div style={{ padding: 16 }}><Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="暂无目录" /></div>;
  }

  return (
    <nav style={{ padding: '8px 0' }}>
      <div style={{ padding: '12px 16px', borderBottom: '1px solid #f0f0f0' }}>
        <Text strong>目录</Text>
      </div>
      <ul style={{ listStyle: 'none', padding: '8px 0', margin: 0 }}>
        {toc.map((item) => (
          <li key={item.id} style={{ paddingLeft: 16 + (item.level - 1) * 12, paddingRight: 16 }}>
            <a
              onClick={() => handleClick(item.id)}
              style={{
                display: 'block',
                padding: '4px 8px',
                color: activeId === item.id ? '#1890ff' : '#595959',
                backgroundColor: activeId === item.id ? '#e6f7ff' : 'transparent',
                borderRadius: 4,
                cursor: 'pointer',
                fontSize: 13,
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap',
              }}
            >
              {item.text}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
};

export default TocNav;