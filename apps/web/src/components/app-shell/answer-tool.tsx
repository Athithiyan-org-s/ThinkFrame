import type { AnswerTool, DirectResult } from '@/lib/local-ai';

export function AnswerGrant({tool, setTool, busy}: {
  tool: AnswerTool | ''; setTool: (tool: AnswerTool | '') => void; busy: boolean;
}) {
  return <label>Allow the answer agent to inspect this prompt once in the Rust sandbox
    <select disabled={busy} value={tool} onChange={event => setTool(event.target.value as AnswerTool | '')}>
      <option value="">No tool access</option>
      <option value="text_stats">Count words, lines and characters</option>
      <option value="sha256">Compute SHA-256</option>
    </select>
  </label>;
}

export function ToolReceipt({result}: {result: DirectResult}) {
  const activity = result.tool_activity;
  if (!activity) return null;
  return <details><summary>Answer agent · {activity.tool}</summary>
    <p>Invocation {activity.invocation_id}</p>
    <pre>{JSON.stringify(activity.data, null, 2)}</pre>
  </details>;
}
