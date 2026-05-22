import type { StreamEvent } from '../types/workflow';

interface Props {
  events: StreamEvent[];
}

const TYPE_BADGE: Record<string, string> = {
  workflow_started:   'bg-blue-900 text-blue-300',
  workflow_complete:  'bg-green-900 text-green-300',
  workflow_error:     'bg-red-900 text-red-300',
  on_chain_start:     'bg-gray-700 text-gray-300',
  on_chain_end:       'bg-gray-700 text-gray-400',
  on_tool_start:      'bg-purple-900 text-purple-300',
  on_tool_end:        'bg-purple-900 text-purple-400',
};

function formatTime(ts: number) {
  return new Date(ts).toLocaleTimeString([], { hour12: false });
}

export default function EventLog({ events }: Props) {
  return (
    <div className="bg-gray-900 border border-gray-700 rounded-xl p-5">
      <h2 className="text-lg font-semibold text-white mb-3">
        Event Log
        <span className="ml-2 text-xs text-gray-500 font-normal">{events.length} events</span>
      </h2>

      {events.length === 0 ? (
        <p className="text-sm text-gray-500">No events yet.</p>
      ) : (
        <div className="space-y-1 max-h-64 overflow-y-auto font-mono text-xs">
          {events.map((ev, i) => (
            <div key={i} className="flex items-start gap-2 py-1 border-b border-gray-800 last:border-0">
              <span className="text-gray-600 flex-shrink-0 w-20">{formatTime(ev.timestamp)}</span>
              <span className={`px-1.5 py-0.5 rounded text-xs flex-shrink-0 ${TYPE_BADGE[ev.type] ?? 'bg-gray-800 text-gray-400'}`}>
                {ev.type}
              </span>
              {ev.name && (
                <span className="text-gray-300">{ev.name}</span>
              )}
              {ev.error && (
                <span className="text-red-400">{ev.error}</span>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
