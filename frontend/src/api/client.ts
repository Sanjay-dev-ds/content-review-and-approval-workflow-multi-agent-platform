import type { TaskStatus } from '../types/workflow';

const BASE = '/api/v1';

export async function submitContentRequest(
  contentType: string,
  request: string,
): Promise<{ task_id: string; status: string }> {
  const res = await fetch(`${BASE}/content`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content_type: contentType, request }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function fetchTaskStatus(taskId: string): Promise<TaskStatus> {
  const res = await fetch(`${BASE}/content/${taskId}/status`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function submitHumanDecision(
  taskId: string,
  decision: 'approved' | 'changes_requested',
  comments: string,
): Promise<{ task_id: string; status: string }> {
  const res = await fetch(`${BASE}/content/${taskId}/decision`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ decision, comments }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
