import type { NodeState } from '../types/workflow';

interface Props {
  nodeStates: Record<string, NodeState>;
}

const STATUS_STYLES: Record<string, string> = {
  idle:      'bg-gray-800 border-gray-600 text-gray-400',
  running:   'bg-blue-900 border-blue-400 text-blue-200 animate-pulse',
  completed: 'bg-green-900 border-green-500 text-green-200',
  failed:    'bg-red-900 border-red-500 text-red-200',
};

const STATUS_DOT: Record<string, string> = {
  idle:      'bg-gray-600',
  running:   'bg-blue-400 animate-ping',
  completed: 'bg-green-400',
  failed:    'bg-red-400',
};

function Node({ id, nodeStates }: { id: string; nodeStates: Record<string, NodeState> }) {
  const s = nodeStates[id] ?? { status: 'idle' };
  return (
    <div className={`flex items-center gap-2 px-3 py-1.5 rounded-lg border text-xs font-mono ${STATUS_STYLES[s.status]}`}>
      <span className={`w-2 h-2 rounded-full flex-shrink-0 ${STATUS_DOT[s.status]}`} />
      {id}
    </div>
  );
}

function Arrow() {
  return <div className="text-gray-600 text-xs flex justify-center select-none">↓</div>;
}

function Row({ children }: { children: React.ReactNode }) {
  return <div className="flex gap-2 justify-center flex-wrap">{children}</div>;
}

export default function WorkflowGraph({ nodeStates }: Props) {
  return (
    <div className="bg-gray-900 border border-gray-700 rounded-xl p-6">
      <h2 className="text-lg font-semibold text-white mb-5">Workflow Graph</h2>

      <div className="space-y-2">
        <Row><Node id="coordinator" nodeStates={nodeStates} /></Row>
        <Arrow />
        <Row>
          <Node id="writer" nodeStates={nodeStates} />
          <Node id="researcher" nodeStates={nodeStates} />
          <Node id="compliance" nodeStates={nodeStates} />
        </Row>
        <Arrow />
        <Row><Node id="reviewer" nodeStates={nodeStates} /></Row>

        {/* Fork after reviewer */}
        <div className="flex justify-center gap-12">
          <div className="flex flex-col items-center gap-2">
            <div className="text-gray-600 text-xs">↙ rejected</div>
            <Node id="orchestrator" nodeStates={nodeStates} />
          </div>
          <div className="flex flex-col items-center gap-2">
            <div className="text-gray-600 text-xs">↘ accepted</div>
            <Node id="human_gate" nodeStates={nodeStates} />
          </div>
        </div>

        <Arrow />
        <Row><Node id="publisher" nodeStates={nodeStates} /></Row>
      </div>

      {/* Legend */}
      <div className="mt-5 flex gap-4 justify-center text-xs text-gray-500">
        {(['idle','running','completed','failed'] as const).map(s => (
          <span key={s} className="flex items-center gap-1">
            <span className={`w-2 h-2 rounded-full ${STATUS_DOT[s].replace(' animate-ping','').replace(' animate-pulse','')}`} />
            {s}
          </span>
        ))}
      </div>
    </div>
  );
}
