import React, { useMemo } from 'react';
import Tree from 'react-d3-tree';
import { TrieNode } from '@/services/api';

interface TrieViewerProps {
  trieData: TrieNode | null;
}

const TrieViewer: React.FC<TrieViewerProps> = ({ trieData }) => {
  const formattedData = useMemo(() => {
    if (!trieData) return null;

    const formatNode = (node: TrieNode): any => {
      const isFile = node.hash !== null;
      return {
        name: node.name,
        attributes: {
          hash: node.hash ? `${node.hash.substring(0, 7)}...` : undefined,
          isFile
        },
        children: node.children ? node.children.map(formatNode) : [],
      };
    };

    return formatNode(trieData);
  }, [trieData]);

  if (!formattedData) {
    return <div className="h-full flex items-center justify-center text-slate-500 tracking-wide font-medium">Index is completely empty</div>;
  }

  return (
    <div style={{ width: '100%', height: '400px' }} className="w-full h-full relative">
      <Tree 
        data={formattedData} 
        orientation="horizontal"
        pathFunc="step"
        translate={{ x: 120, y: 200 }}
        nodeSize={{ x: 280, y: 80 }}
        enableLegacyTransitions={true}
        transitionDuration={400}
        renderCustomNodeElement={({ nodeDatum }) => {
          const attrs = nodeDatum.attributes as any;
          const isFile = attrs?.isFile;
          
          return (
            <g>
              {isFile ? (
                // Emerald file indicator (Light mode)
                <path d="M-6 -8 H4 C5 -8 6 -7 6 -6 V8 C6 9 5 10 4 10 H-6 C-7 10 -8 9 -8 8 V-6 C-8 -7 -7 -8 -6 -8 Z" 
                  fill="#10b981" stroke="#059669" strokeWidth="2" 
                />
              ) : (
                // Cyan folder tracker indicator (Light mode)
                <circle r={12} fill="#0ea5e9" stroke="#0284c7" strokeWidth="2" />
              )}

              {/* Force stroke removal to prevent inherited CSS drawing artifact outlines */}
              <text fill="#0f172a" stroke="none" strokeWidth="0" x="20" dy="5" fontSize="15" fontWeight="500" style={{ pointerEvents: 'none' }}>
                {nodeDatum.name} {isFile && <tspan fill="#64748b" stroke="none" strokeWidth="0" fontSize="12" fontFamily="monospace" dx="8">({attrs.hash})</tspan>}
              </text>
            </g>
          );
        }}
      />
    </div>
  );
};

export default TrieViewer;
