import React, { useState } from 'react';
import { fetchTreeDiff, TreeDiffResponse, CommitGraphNode } from '@/services/api';
import { GitCompareArrows } from 'lucide-react';

interface DebugPanelProps {
  commits: CommitGraphNode[];
  onCompareUpdate: (diff: TreeDiffResponse | null) => void;
}

const DebugPanel: React.FC<DebugPanelProps> = ({ commits, onCompareUpdate }) => {
  const [oldCommit, setOldCommit] = useState('');
  const [newCommit, setNewCommit] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<TreeDiffResponse | null>(null);

  const handleCompare = async () => {
    if (!oldCommit || !newCommit) {
      setError('Select both commits');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const diff = await fetchTreeDiff(oldCommit, newCommit);
      setResult(diff);
      onCompareUpdate(diff);
    } catch (err: any) {
      setError(err.message || 'Comparison failed');
      onCompareUpdate(null);
    }
    setLoading(false);
  };

  const handleClear = () => {
    setOldCommit('');
    setNewCommit('');
    setResult(null);
    onCompareUpdate(null);
  }

  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-6 text-slate-800 shadow-md">
      <h3 className="text-xl font-bold mb-6 flex items-center gap-3 text-slate-900">
        <div className="p-2 bg-amber-50 rounded-lg border border-amber-100 shadow-sm">
          <GitCompareArrows className="w-5 h-5 text-amber-600" />
        </div>
        Structural Diff Analyzer
      </h3>
      
      <div className="flex flex-col lg:flex-row gap-5 items-end mb-6">
        <div className="flex-1 w-full">
          <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Base State</label>
          <select 
            value={oldCommit} 
            onChange={(e) => setOldCommit(e.target.value)}
            className="w-full bg-slate-50 text-slate-900 border border-slate-200 rounded-xl p-2.5 focus:ring-2 focus:ring-amber-500/50 focus:border-amber-500/50 outline-none transition-all shadow-sm"
          >
            <option value="" className="text-slate-400">-- Select Base --</option>
            {commits.map(c => (
              <option key={c.id} value={c.id} className="text-slate-800">[{c.id.substring(0,7)}] {c.message}</option>
            ))}
          </select>
        </div>
        
        <div className="flex-1 w-full">
          <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Target State</label>
          <select 
            value={newCommit} 
            onChange={(e) => setNewCommit(e.target.value)}
            className="w-full bg-slate-50 text-slate-900 border border-slate-200 rounded-xl p-2.5 focus:ring-2 focus:ring-indigo-500/50 focus:border-indigo-500/50 outline-none transition-all shadow-sm"
          >
            <option value="" className="text-slate-400">-- Select Target --</option>
            {commits.map(c => (
              <option key={c.id} value={c.id} className="text-slate-800">[{c.id.substring(0,7)}] {c.message}</option>
            ))}
          </select>
        </div>
        
        <div className="flex gap-3 w-full lg:w-auto">
          <button 
            onClick={handleCompare}
            disabled={loading}
            className="flex-1 lg:flex-none bg-amber-600 hover:bg-amber-700 text-white shadow-sm px-6 py-2.5 rounded-xl font-semibold transition-all transform active:scale-95 border border-amber-700"
          >
            {loading ? 'Mapping...' : 'Compute Intersection'}
          </button>
          <button onClick={handleClear} className="bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 px-5 py-2.5 rounded-xl font-medium transition-all shadow-sm">Clear</button>
        </div>
      </div>

      {error && <div className="text-red-700 bg-red-50 border border-red-200 p-3 rounded-lg mb-4 text-sm font-medium">{error}</div>}

      {result && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mt-8">
          <div className="bg-amber-50/50 p-5 rounded-xl border border-amber-200 shadow-sm">
            <h4 className="text-amber-700 font-bold mb-3 flex items-center justify-between">
              Modified / Inserted
              <span className="bg-amber-100 text-amber-800 text-xs px-2.5 py-1 rounded-full font-mono border border-amber-200">{result.changed_nodes.length} hashes</span>
            </h4>
            <div className="h-40 overflow-y-auto pr-2 custom-scrollbar">
              <ul className="text-[13px] space-y-1.5 font-mono text-slate-700">
                {result.changed_nodes.length === 0 ? <li className="text-slate-400 italic">Structural parity maintained</li> : 
                 result.changed_nodes.map(h => <li key={h} className="break-all border-l-2 border-amber-400 pl-2">{h}</li>)}
              </ul>
            </div>
          </div>
          
          <div className="bg-slate-50/80 p-5 rounded-xl border border-slate-200 shadow-sm">
            <h4 className="text-slate-600 font-bold mb-3 flex items-center justify-between">
              Structurally Preserved
              <span className="bg-slate-200 text-slate-700 text-xs px-2.5 py-1 rounded-full font-mono border border-slate-300">{result.unchanged_nodes.length} hashes</span>
            </h4>
            <div className="h-40 overflow-y-auto pr-2 custom-scrollbar">
              <ul className="text-[13px] space-y-1.5 font-mono text-slate-500">
                {result.unchanged_nodes.length === 0 ? <li className="text-slate-400 italic">No nodes survived</li> : 
                 result.unchanged_nodes.map(h => <li key={h} className="break-all border-l-2 border-slate-300 pl-2">{h}</li>)}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DebugPanel;
