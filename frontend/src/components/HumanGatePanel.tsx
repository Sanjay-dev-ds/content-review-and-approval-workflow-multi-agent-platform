import { useState } from 'react';
import { submitHumanDecision } from '../api/client';

interface Props {
  taskId: string;
  humanDecision: string | null;
  onDecisionSubmitted: () => void;
}

export default function HumanGatePanel({ taskId, humanDecision, onDecisionSubmitted }: Props) {
  const [comments, setComments] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (humanDecision) {
    const approved = humanDecision === 'approved';
    return (
      <div className={`border rounded-xl p-5 ${approved ? 'bg-green-950 border-green-700' : 'bg-yellow-950 border-yellow-700'}`}>
        <p className={`font-semibold ${approved ? 'text-green-300' : 'text-yellow-300'}`}>
          Human Gate: {approved ? 'Approved ✓' : 'Changes Requested'}
        </p>
      </div>
    );
  }

  async function decide(decision: 'approved' | 'changes_requested') {
    setLoading(true);
    setError(null);
    try {
      await submitHumanDecision(taskId, decision, comments);
      onDecisionSubmitted();
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-yellow-950 border border-yellow-700 rounded-xl p-6 space-y-4">
      <div>
        <h2 className="text-lg font-semibold text-yellow-300">Human Approval Required</h2>
        <p className="text-sm text-yellow-500 mt-1">Review the draft and approve or request changes.</p>
      </div>

      <textarea
        value={comments}
        onChange={e => setComments(e.target.value)}
        rows={3}
        placeholder="Optional revision notes…"
        className="w-full bg-yellow-900/30 border border-yellow-700 rounded-lg px-3 py-2 text-yellow-100 text-sm resize-none focus:outline-none placeholder-yellow-700"
      />

      {error && <p className="text-red-400 text-sm">{error}</p>}

      <div className="flex gap-3">
        <button
          onClick={() => decide('approved')}
          disabled={loading}
          className="flex-1 py-2 bg-green-700 hover:bg-green-600 disabled:opacity-40 rounded-lg text-white font-medium text-sm transition-colors"
        >
          Approve
        </button>
        <button
          onClick={() => decide('changes_requested')}
          disabled={loading}
          className="flex-1 py-2 bg-yellow-700 hover:bg-yellow-600 disabled:opacity-40 rounded-lg text-white font-medium text-sm transition-colors"
        >
          Request Changes
        </button>
      </div>
    </div>
  );
}
