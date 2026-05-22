import './index.css';
import { useTaskStream } from './hooks/useTaskStream';
import SubmitForm from './components/SubmitForm';
import WorkflowGraph from './components/WorkflowGraph';
import ReviewerPanel from './components/ReviewerPanel';
import HumanGatePanel from './components/HumanGatePanel';
import EventLog from './components/EventLog';
import StatusBanner from './components/StatusBanner';

export default function App() {
  const { state, startStream, reset } = useTaskStream();
  const isRunning = state.workflowStatus === 'running';
  const isAwaiting = state.workflowStatus === 'awaiting_human';

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      {/* Header */}
      <header className="border-b border-gray-800 px-6 py-4">
        <h1 className="text-xl font-bold text-white">
          Content Review &amp; Approval
          <span className="ml-2 text-xs text-gray-500 font-normal font-mono">Operations Center</span>
        </h1>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-6 space-y-6">

        {/* Status banner */}
        <StatusBanner
          taskId={state.taskId}
          workflowStatus={state.workflowStatus}
          onReset={reset}
        />

        {/* Top row: form + graph */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {state.workflowStatus === 'idle' ? (
            <SubmitForm
              onTaskStarted={startStream}
              disabled={isRunning}
            />
          ) : (
            <div className="bg-gray-900 border border-gray-700 rounded-xl p-6 flex items-center justify-center">
              <p className="text-sm text-gray-500">
                Task <span className="font-mono text-gray-300">{state.taskId}</span> is active.
                <br />Click "New request" in the banner to start another.
              </p>
            </div>
          )}

          <WorkflowGraph nodeStates={state.nodeStates} />
        </div>

        {/* Reviewer panel (always visible once score arrives) */}
        <ReviewerPanel
          score={state.reviewerScore}
          verdict={state.reviewerVerdict}
          failures={state.reviewerFailures}
        />

        {/* Human gate — show when awaiting or after decision */}
        {(isAwaiting || state.humanDecision) && state.taskId && (
          <HumanGatePanel
            taskId={state.taskId}
            humanDecision={state.humanDecision}
            onDecisionSubmitted={() => {
              /* State will refresh via the status-poll in the hook */
            }}
          />
        )}

        {/* Publish confirmation */}
        {state.publishMetadata?.status === 'published' && (
          <div className="bg-green-950 border border-green-700 rounded-xl p-5">
            <p className="font-semibold text-green-300">Content Published ✓</p>
            <pre className="mt-2 text-xs text-green-400 overflow-x-auto">
              {JSON.stringify(state.publishMetadata, null, 2)}
            </pre>
          </div>
        )}

        {/* Event log */}
        <EventLog events={state.events} />
      </main>
    </div>
  );
}
