export type NodeStatus = 'idle' | 'running' | 'completed' | 'failed';

export interface NodeState {
  status: NodeStatus;
  startedAt?: number;
  completedAt?: number;
}

export interface StreamEvent {
  type: string;
  name?: string;
  run_id?: string;
  task_id?: string;
  data?: Record<string, unknown>;
  error?: string;
  timestamp: number;
}

export interface ReviewerFailure {
  criterion: string;
  agent: string;
  note: string;
  severity: 'block' | 'warn';
}

export interface TaskStatus {
  task_id: string;
  status: string;
  reviewer_score: number | null;
  reviewer_verdict: string | null;
  human_decision: string | null;
  publish_metadata: Record<string, unknown>;
  audit_trail: Record<string, unknown>[];
}

export interface TaskState {
  taskId: string | null;
  workflowStatus: 'idle' | 'running' | 'awaiting_human' | 'completed' | 'error';
  nodeStates: Record<string, NodeState>;
  events: StreamEvent[];
  currentDraft: string;
  reviewerScore: number | null;
  reviewerVerdict: string | null;
  reviewerFailures: ReviewerFailure[];
  humanDecision: string | null;
  publishMetadata: Record<string, unknown>;
}
