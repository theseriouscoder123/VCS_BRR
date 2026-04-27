import axios from 'axios';

// Switched to relative path matching host so the Python API overlay serves it transparently
const BASE_URL = '/api';

export interface RepoInfoResponse {
  name: string;
  path: string;
}

export interface CommitGraphNode {
  id: string;
  message: string;
  parent: string | null;
  timestamp: number;
}

export interface CommitGraphResponse {
  nodes: CommitGraphNode[];
}

export interface TreeNode {
  name: string;
  type: string;
  hash: string;
  children?: TreeNode[];
}

export interface TrieNode {
  name: string;
  hash: string | null;
  children?: TrieNode[];
}

export interface TreeDiffResponse {
  changed_nodes: string[];
  unchanged_nodes: string[];
}

export const fetchRepoInfo = async (): Promise<RepoInfoResponse> => {
  const { data } = await axios.get(`${BASE_URL}/repo/info`);
  return data;
};

export const fetchCommitGraph = async (): Promise<CommitGraphResponse> => {
  const { data } = await axios.get(`${BASE_URL}/commit/commit-graph`);
  return data;
};

export const fetchTree = async (commitHash: string): Promise<TreeNode> => {
  const { data } = await axios.get(`${BASE_URL}/tree/${commitHash}`);
  return data;
};

export const fetchTrie = async (): Promise<TrieNode> => {
  const { data } = await axios.get(`${BASE_URL}/tree/trie`);
  return data;
};

export const fetchTreeDiff = async (oldCommit: string, newCommit: string): Promise<TreeDiffResponse> => {
  const { data } = await axios.get(`${BASE_URL}/debug/tree-diff`, {
    params: { old_commit: oldCommit, new_commit: newCommit }
  });
  return data;
};

export default axios;
