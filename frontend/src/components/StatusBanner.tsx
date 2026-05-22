interface Props {
  taskId: string | null;
  workflowStatus: string;
  onReset: () => void;
}

const BANNER: Record<string, { label: string; style: string }> = {
  idle:           { label: 'Ready',                style: 'bg-gray-800 text-gray-400' },
  running:        { label: 'Workflow running…',   style: 'bg-blue-900 text-blue-300 animate-pulse' },
  awaiting_human: { label: 'Awaiting human approval', style: 'bg-yellow-900 text-yellow-300' },
  completed:      { label: 'Workflow complete ✓', style: 'bg-green-900 text-green-300' },
  error:          { label: 'Workflow error',       style: 'bg-red-900 text-red-300' },
};

export default function StatusBanner({ taskId, workflowStatus, onReset }: Props) {
  const { label, style } = BANNER[workflowStatus] ?? BANNER.idle;
  return (
    <div className={`flex items-center justify-between rounded-xl px-4 py-3 text-sm font-medium ${style}`}>
      <span>
        {label}
        {taskId && <span className="ml-2 font-mono text-xs opacity-60">{taskId}</span>}
      </span>
      {workflowStatus !== 'idle' && (
        <button
          onClick={onReset}
          className="text-xs underline opacity-70 hover:opacity-100"
        >
          New request
        </button>
      )}
    </div>
  );
}
