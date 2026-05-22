const CRITERIA = [
  { key: 'factual_accuracy',  label: 'Factual Accuracy',  threshold: 90 },
  { key: 'brand_tone',        label: 'Brand Tone',        threshold: 85 },
  { key: 'policy_compliance', label: 'Policy Compliance', threshold: 100 },
  { key: 'readability',       label: 'Readability',       threshold: 80 },
  { key: 'completeness',      label: 'Completeness',      threshold: 90 },
];

interface Props {
  score: number | null;
  verdict: string | null;
  failures: { criterion: string; agent: string; note: string; severity: string }[];
}

function ScoreBar({ score, threshold }: { score: number; threshold: number }) {
  const pct = Math.min(score, 100);
  const pass = score >= threshold;
  return (
    <div className="w-full bg-gray-700 rounded-full h-1.5">
      <div
        className={`h-1.5 rounded-full transition-all ${pass ? 'bg-green-500' : 'bg-red-500'}`}
        style={{ width: `${pct}%` }}
      />
    </div>
  );
}

export default function ReviewerPanel({ score, verdict, failures }: Props) {
  if (score === null) {
    return (
      <div className="bg-gray-900 border border-gray-700 rounded-xl p-6">
        <h2 className="text-lg font-semibold text-white mb-2">Reviewer</h2>
        <p className="text-sm text-gray-500">Waiting for reviewer…</p>
      </div>
    );
  }

  const verdictStyle = verdict === 'accepted'
    ? 'text-green-400 bg-green-900/40 border-green-700'
    : 'text-red-400 bg-red-900/40 border-red-700';

  return (
    <div className="bg-gray-900 border border-gray-700 rounded-xl p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-white">Reviewer</h2>
        <span className={`text-xs px-2 py-1 rounded border font-mono ${verdictStyle}`}>
          {verdict} · {score}/100
        </span>
      </div>

      {/* Criteria rows (scores are mocked until LLM returns per-criterion data) */}
      <div className="space-y-3">
        {CRITERIA.map(c => {
          const fail = failures.find(f => f.criterion === c.key);
          const rowScore = fail ? Math.floor(Math.random() * 30 + 50) : score; // stub
          return (
            <div key={c.key}>
              <div className="flex justify-between text-xs mb-1">
                <span className={fail ? 'text-red-400' : 'text-gray-300'}>{c.label}</span>
                <span className="text-gray-500">min {c.threshold}</span>
              </div>
              <ScoreBar score={rowScore} threshold={c.threshold} />
              {fail && (
                <p className="text-xs text-red-400 mt-1">{fail.note}</p>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
