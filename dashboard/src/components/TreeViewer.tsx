import React, { useMemo } from 'react';
import Tree from 'react-d3-tree';
import { TreeNode } from '@/services/api';

interface TreeViewerProps {
  treeData: TreeNode | null;
  changedNodes?: string[];
  unchangedNodes?: string[];
}

const TreeViewer: React.FC<TreeViewerProps> = ({ treeData, changedNodes, unchangedNodes }) => {
  const formattedData = useMemo(() => {
    if (!treeData) return null;

      const formatNode = (node: TreeNode): any => {
      // Light Theme Ocean Base colors
      let nodeColor = '#0ea5e9'; // Cyan 500
      let strokeColor = '#0284c7'; // Cyan 600
      
      // Node overrides from Diff
      if (changedNodes && changedNodes.includes(node.hash)) {
        nodeColor = '#f59e0b'; // Amber 500
        strokeColor = '#d97706'; // Amber 600
      }
      if (unchangedNodes && unchangedNodes.includes(node.hash)) {
        nodeColor = '#cbd5e1'; // Slate 300
        strokeColor = '#94a3b8'; // Slate 400
      }
      
      return {
        name: node.name,
        attributes: {
          type: node.type,
          hash: node.hash ? `${node.hash.substring(0, 7)}...` : 'n/a',
          fill: nodeColor,
          stroke: strokeColor,
        },
        children: node.children ? node.children.map(formatNode) : [],
      };
    };

    return formatNode(treeData);
  }, [treeData, changedNodes, unchangedNodes]);

  if (!formattedData) {
    return <div className="h-full flex items-center justify-center text-slate-400 font-medium tracking-wide">Select a snapshot to visualize its Merkle tree</div>;
  }

  return (
    <div style={{ width: '100%', height: '500px' }} className="w-full h-full relative">
      <Tree 
        data={formattedData} 
        orientation="vertical"
        pathFunc="step"
        translate={{ x: 300, y: 70 }}
        nodeSize={{ x: 220, y: 120 }}
        enableLegacyTransitions={true}
        transitionDuration={400}
        renderCustomNodeElement={({ nodeDatum }) => {
          const attrs = nodeDatum.attributes as any;
          const isTree = attrs.type === 'tree';
          return (
            <g>
              {/* Premium Light Theme Shapes without dark shadows */}
              {isTree ? (
                <circle 
                  r={14} 
                  fill={attrs.fill} 
                  stroke={attrs.stroke} 
                  strokeWidth="2.5" 
                />
              ) : (
                <rect 
                  width={24} height={24} 
                  x={-12} y={-12} 
                  rx={6} 
                  fill={attrs.fill} 
                  stroke={attrs.stroke} 
                  strokeWidth="2"
                />
              )}

              {/* Force stroke removal to prevent inherited CSS drawing artifact outlines */}
              <text fill="#0f172a" stroke="none" strokeWidth="0" x="24" dy="-6" fontSize="15" fontWeight="600" style={{ pointerEvents: 'none' }}>
                {nodeDatum.name}
              </text>
              <text fill="#64748b" stroke="none" strokeWidth="0" x="24" dy="14" fontSize="12" fontFamily="monospace" style={{ pointerEvents: 'none' }}>
                [{attrs.type}] {attrs.hash}
              </text>
            </g>
          );
        }}
      />
    </div>
  );
};

export default TreeViewer;
