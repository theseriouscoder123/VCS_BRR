'use client';
import React, { useEffect, useState } from 'react';
import { 
  CommitGraphNode, 
  TreeNode, 
  TrieNode, 
  TreeDiffResponse,
  fetchCommitGraph, 
  fetchTree, 
  fetchTrie 
} from '@/services/api';
import GraphViewer from '@/components/GraphViewer';
import TreeViewer from '@/components/TreeViewer';
import TrieViewer from '@/components/TrieViewer';
import DebugPanel from '@/components/DebugPanel';
import { GitBranch, FolderTree, Network, Terminal, Bug } from 'lucide-react';

type TabView = 'graph' | 'trie' | 'debug';

export default function Home() {
  const [commits, setCommits] = useState<CommitGraphNode[]>([]);
  const [activeCommit, setActiveCommit] = useState<string | null>(null);
  const [treeData, setTreeData] = useState<TreeNode | null>(null);
  const [trieData, setTrieData] = useState<TrieNode | null>(null);
  const [diffParams, setDiffParams] = useState<TreeDiffResponse | null>(null);
  const [repoName, setRepoName] = useState<string>('Nexus VCS');
  const [error, setError] = useState<string>('');
  
  const [activeTab, setActiveTab] = useState<TabView>('graph');

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      try {
        const { fetchRepoInfo } = await import('@/services/api');
        const repo = await fetchRepoInfo();
        if (repo && repo.name) {
          setRepoName(repo.name);
        }
      } catch (e) {
        console.warn('Could not fetch repo info');
      }

      const graph = await fetchCommitGraph();
      setCommits(graph.nodes);
      if (graph.nodes.length > 0) {
        handleCommitSelect(graph.nodes[0].id);
      }
      
      const trie = await fetchTrie();
      setTrieData(trie);
    } catch (err: any) {
      setError('Failed to connect to VCS API backend.');
    }
  };

  const handleCommitSelect = async (commitId: string) => {
    try {
      setActiveCommit(commitId);
      const tree = await fetchTree(commitId);
      setTreeData(tree);
      setDiffParams(null);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900 font-sans flex flex-col selection:bg-indigo-100 selection:text-indigo-900">
      
      {/* Light Glassmorphic Header */}
      <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-xl border-b border-slate-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="p-2.5 bg-indigo-50 rounded-xl border border-indigo-100 shadow-sm">
              <Terminal className="text-indigo-600 w-7 h-7" />
            </div>
            <div>
              <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight drop-shadow-sm">{repoName}</h1>
              <p className="text-indigo-600 font-mono text-[11px] uppercase tracking-[0.2em] mt-0.5">Nexus Data Structures</p>
            </div>
          </div>

          {/* Segmented Control Navigation */}
          <div className="hidden md:flex bg-slate-100/80 p-1.5 rounded-full border border-slate-200 shadow-inner">
            <button 
              onClick={() => setActiveTab('graph')}
              className={`flex items-center gap-2 px-6 py-2 rounded-full text-sm font-semibold transition-all duration-300 ${
                activeTab === 'graph' 
                  ? 'bg-white text-indigo-700 shadow-sm border border-slate-200/50' 
                  : 'text-slate-500 hover:text-slate-700 hover:bg-slate-200/50'
              }`}
            >
              <Network className="w-4 h-4" />
              Graph & Tree
            </button>
            
            <button 
              onClick={() => setActiveTab('trie')}
              className={`flex items-center gap-2 px-6 py-2 rounded-full text-sm font-semibold transition-all duration-300 ${
                activeTab === 'trie' 
                  ? 'bg-white text-emerald-700 shadow-sm border border-slate-200/50' 
                  : 'text-slate-500 hover:text-slate-700 hover:bg-slate-200/50'
              }`}
            >
              <GitBranch className="w-4 h-4" />
              Staging Trie
            </button>
            
            <button 
              onClick={() => setActiveTab('debug')}
              className={`flex items-center gap-2 px-6 py-2 rounded-full text-sm font-semibold transition-all duration-300 ${
                activeTab === 'debug' 
                  ? 'bg-white text-amber-700 shadow-sm border border-slate-200/50' 
                  : 'text-slate-500 hover:text-slate-700 hover:bg-slate-200/50'
              }`}
            >
              <Bug className="w-4 h-4" />
              Diff Analyzer
            </button>
          </div>
        </div>
      </header>
      
      <div className="max-w-[1400px] mx-auto w-full px-6 py-8 flex-1 flex flex-col">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 font-mono text-sm p-4 rounded-xl mb-8 shadow-sm flex items-center gap-3">
            <span className="w-2 h-2 rounded-full bg-red-600 animate-pulse"></span>
            {error}
          </div>
        )}

        {/* Tab Contents */}
        <div className="flex-1 min-h-[600px] animate-in fade-in slide-in-from-bottom-4 duration-700">
          
          {/* GRAPH TAB */}
          {activeTab === 'graph' && (
            <div className="grid grid-cols-1 lg:grid-cols-[1fr_2fr] gap-8 h-full">
              <div className="flex flex-col">
                <div className="bg-white rounded-2xl border border-slate-200 shadow-md flex-1 flex flex-col overflow-hidden">
                  <div className="px-6 py-5 border-b border-slate-100 bg-slate-50">
                    <h2 className="text-lg font-bold flex items-center gap-2 text-slate-800">
                      <Network className="text-indigo-600 w-5 h-5" />
                      Commit Topology
                    </h2>
                  </div>
                  <div className="flex-1 relative bg-slate-50/50">
                    <GraphViewer commits={commits} onCommitSelect={handleCommitSelect} />
                  </div>
                  <div className="px-5 py-3 border-t border-slate-100 bg-slate-50">
                    <p className="text-xs text-slate-500 font-medium">Select a node to inspect its internal structure.</p>
                  </div>
                </div>
              </div>

              <div className="flex flex-col">
                <div className="bg-white rounded-2xl border border-slate-200 shadow-md flex-1 flex flex-col overflow-hidden">
                  <div className="px-6 py-5 border-b border-slate-100 bg-slate-50 flex justify-between items-center">
                    <h2 className="text-lg font-bold flex items-center gap-2 text-slate-800">
                      <FolderTree className="text-indigo-600 w-5 h-5" />
                      Merkle Resolution
                    </h2>
                    <span className="font-mono text-xs bg-indigo-50 px-3 py-1.5 rounded-lg text-indigo-700 border border-indigo-200 shadow-sm">
                      {activeCommit ? `HEAD / ${activeCommit.substring(0,7)}` : 'Awaiting Selection'}
                    </span>
                  </div>
                  <div className="flex-1 relative bg-white overflow-hidden">
                    <TreeViewer treeData={treeData} />
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TRIE TAB */}
          {activeTab === 'trie' && (
            <div className="h-full flex flex-col">
              <div className="bg-white rounded-2xl border border-slate-200 shadow-md flex-1 flex flex-col overflow-hidden">
                <div className="px-8 py-6 border-b border-slate-100 bg-slate-50">
                  <h2 className="text-2xl font-bold flex items-center gap-3 text-slate-800">
                    <GitBranch className="text-emerald-600 w-7 h-7" />
                    Staging Environment Cache
                  </h2>
                  <p className="text-sm text-slate-500 mt-2">
                    Visualizing the live <code className="bg-slate-100 px-1.5 py-0.5 rounded text-emerald-700 font-mono text-[11px] border border-slate-200">index</code> hierarchy tracking modified files.
                  </p>
                </div>
                <div className="flex-1 relative bg-white shadow-inner">
                  <TrieViewer trieData={trieData} />
                </div>
              </div>
            </div>
          )}

          {/* DEBUG TAB */}
          {activeTab === 'debug' && (
            <div className="grid grid-cols-1 gap-8 max-w-5xl mx-auto w-full">
              <DebugPanel commits={commits} onCompareUpdate={(diff) => setDiffParams(diff)} />
              
              {diffParams && (
                <div className="bg-white rounded-2xl border border-amber-200 shadow-md overflow-hidden animate-in zoom-in-95 duration-500">
                  <div className="px-6 py-5 border-b border-slate-100 bg-amber-50/50 flex justify-between items-center">
                    <h3 className="text-lg font-bold flex items-center gap-2 text-slate-800">
                      Visualizing Target Commit Differences
                    </h3>
                    <div className="flex gap-2">
                      <span className="text-[10px] font-bold uppercase tracking-wider bg-amber-100 text-amber-700 border border-amber-300 px-3 py-1.5 rounded-full shadow-sm">
                        Diff Heatmap Active
                      </span>
                    </div>
                  </div>
                  <div className="relative bg-white h-[500px]">
                    <TreeViewer 
                      treeData={treeData} 
                      changedNodes={diffParams?.changed_nodes}
                      unchangedNodes={diffParams?.unchanged_nodes}
                    />
                  </div>
                </div>
              )}
            </div>
          )}

        </div>
      </div>
    </main>
  );
}
