import { useCallback, useEffect, useRef, useState } from 'react';
import type { NodeState, StreamEvent, TaskState } from '../types/workflow';
import { fetchTaskStatus } from '../api/client';

const GRAPH_NODES = [
  'coordinator', 'writer', 'researcher', 'compliance',
  'reviewer', 'orchestrator', 'human_gate', 'publisher',
];

function idle(): NodeState {
  return { status: 'idle' };
}

function initialState(): TaskState {
  return {
    taskId: null,
    workflowStatus: 'idle',
    nodeStates: Object.fromEntries(GRAPH_NODES.map(n => [n, idle()])),
    events: [],
    currentDraft: '',
    reviewerScore: null,
    reviewerVerdict: null,
    reviewerFailures: [],
    humanDecision: null,
    publishMetadata: {},
  };
}

// LangGraph may emit node names as "coordinator" or "coordinator_node" etc.
function normalizeNodeName(raw: string): string {
  const name = raw.replace(/_node$/, '').replace(/_gate$/, '_gate');
  return GRAPH_NODES.includes(name) ? name : raw;
}

export function useTaskStream() {
  const [state, setState] = useState<TaskState>(initialState);
  const wsRef = useRef<WebSocket | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const clearPolling = () => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  };

  const closeWs = () => {
    wsRef.current?.close();
    wsRef.current = null;
  };

  const startStream = useCallback((taskId: string) => {
    closeWs();
    clearPolling();

    setState(() => ({
      ...initialState(),
      taskId,
      workflowStatus: 'running',
    }));

    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const ws = new WebSocket(`${protocol}://${window.location.host}/ws/${taskId}`);
    wsRef.current = ws;

    ws.onmessage = (msg) => {
      const event: StreamEvent = { ...JSON.parse(msg.data), timestamp: Date.now() };

      setState(prev => {
        const next = { ...prev };
        next.events = [event, ...prev.events].slice(0, 200);

        const name = event.name ? normalizeNodeName(event.name) : '';

        if (event.type === 'on_chain_start' && GRAPH_NODES.includes(name)) {
          next.nodeStates = {
            ...prev.nodeStates,
            [name]: { status: 'running', startedAt: event.timestamp },
          };
        }

        if (event.type === 'on_chain_end' && GRAPH_NODES.includes(name)) {
          next.nodeStates = {
            ...prev.nodeStates,
            [name]: {
              ...prev.nodeStates[name],
              status: 'completed',
              completedAt: event.timestamp,
            },
          };
        }

        if (event.type === 'workflow_complete') {
          next.workflowStatus = 'completed';
        }

        if (event.type === 'workflow_error') {
          next.workflowStatus = 'error';
        }

        return next;
      });
    };

    ws.onerror = () => {
      setState(prev => ({ ...prev, workflowStatus: 'error' }));
    };

    // Poll status endpoint to pick up reviewer score and human gate state
    pollRef.current = setInterval(async () => {
      try {
        const status = await fetchTaskStatus(taskId);

        setState(prev => ({
          ...prev,
          reviewerScore: status.reviewer_score,
          reviewerVerdict: status.reviewer_verdict,
          humanDecision: status.human_decision,
          publishMetadata: status.publish_metadata,
          workflowStatus:
            status.status === 'published'
              ? 'completed'
              : status.status === 'awaiting_human_approval'
              ? 'awaiting_human'
              : prev.workflowStatus,
        }));

        if (status.status === 'published') clearPolling();
      } catch {
        /* backend may not be ready yet */
      }
    }, 2000);
  }, []);

  const reset = useCallback(() => {
    closeWs();
    clearPolling();
    setState(initialState());
  }, []);

  useEffect(() => () => { closeWs(); clearPolling(); }, []);

  return { state, startStream, reset };
}
