import { useState } from 'react';
import { submitContentRequest } from '../api/client';

interface Props {
  onTaskStarted: (taskId: string) => void;
  disabled: boolean;
}

const CONTENT_TYPES = ['blog', 'social', 'email', 'press_release', 'product_description'];

export default function SubmitForm({ onTaskStarted, disabled }: Props) {
  const [contentType, setContentType] = useState('blog');
  const [request, setRequest] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!request.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const { task_id } = await submitContentRequest(contentType, request);
      onTaskStarted(task_id);
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-gray-900 border border-gray-700 rounded-xl p-6">
      <h2 className="text-lg font-semibold text-white mb-4">New Content Request</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm text-gray-400 mb-1">Content type</label>
          <select
            value={contentType}
            onChange={e => setContentType(e.target.value)}
            disabled={disabled || loading}
            className="w-full bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-blue-500"
          >
            {CONTENT_TYPES.map(t => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm text-gray-400 mb-1">Request</label>
          <textarea
            value={request}
            onChange={e => setRequest(e.target.value)}
            disabled={disabled || loading}
            rows={3}
            placeholder="Write a blog post about AI in healthcare…"
            className="w-full bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-white text-sm resize-none focus:outline-none focus:border-blue-500 placeholder-gray-500"
          />
        </div>

        {error && (
          <p className="text-red-400 text-sm">{error}</p>
        )}

        <button
          type="submit"
          disabled={disabled || loading || !request.trim()}
          className="w-full py-2 px-4 bg-blue-600 hover:bg-blue-500 disabled:opacity-40 disabled:cursor-not-allowed rounded-lg text-white font-medium text-sm transition-colors"
        >
          {loading ? 'Starting…' : 'Run Workflow'}
        </button>
      </form>
    </div>
  );
}
