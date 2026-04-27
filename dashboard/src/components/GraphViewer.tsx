import React, { useMemo } from 'react';
import ReactFlow, { Background, Controls, Edge, Node, MarkerType } from 'reactflow';
import 'reactflow/dist/style.css';
import { CommitGraphNode } from '@/services/api';

interface GraphViewerProps {
  commits: CommitGraphNode[];
  onCommitSelect: (commitId: string) => void;
}

const GraphViewer: React.FC<GraphViewerProps> = ({ commits, onCommitSelect }) => {
  const { nodes, edges } = useMemo(() => {
    const nds: Node[] = [];
    const eds: Edge[] = [];
    
    commits.forEach((c, index) => {
      nds.push({
        id: c.id,
        position: { x: 250, y: index * 120 + 50 },
        data: { label: (
          <div className="flex flex-col items-center">
            <span className="font-mono text-indigo-600 font-bold text-[11px] mb-1 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-100 shadow-sm">
              {c.id.substring(0, 7)}
            </span>
            <span className="font-bold text-slate-800 tracking-tight">{c.message}</span>
          </div>
        )},
        style: {
          background: 'rgba(255, 255, 255, 0.95)',
          backdropFilter: 'blur(8px)',
          border: '1px solid rgba(226, 232, 240, 1)',
          borderRadius: '12px',
          padding: '12px 20px',
          cursor: 'pointer',
          boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03)',
          minWidth: '180px',
        }
      });
      
      if (c.parent) {
        eds.push({
          id: `e-${c.id}-${c.parent}`,
          source: c.parent,
          target: c.id,
          animated: true,
          type: 'smoothstep',
          style: { stroke: '#94a3b8', strokeWidth: 2 },
          markerEnd: {
            type: MarkerType.ArrowClosed,
            color: '#94a3b8',
          },
        });
      }
    });
    
    return { nodes: nds, edges: eds };
  }, [commits]);

  return (
    <div style={{ height: '400px', width: '100%' }} className="relative bg-slate-50/50">
      <ReactFlow 
        nodes={nodes} 
        edges={edges} 
        onNodeClick={(_, node) => onCommitSelect(node.id)}
        fitView
      >
        <Background color="#cbd5e1" gap={20} size={1.5} />
        <Controls className="bg-white border-slate-200 fill-slate-600 shadow-md rounded-lg overflow-hidden" />
      </ReactFlow>
    </div>
  );
};

export default GraphViewer;
