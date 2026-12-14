'use client';
import { useState } from 'react';
import type { Version } from '@/lib/library';

type Change = {
  operation: string;
  copy_id?: string;
  source_revision: number;
  source_id: string;
};
type Row = {
  publication?: Version;
  installation?: { copy_id: string; source_revision: number };
  compatibility: string;
  permissions: string[];
  actions: Change[];
  changed?: boolean;
};

export default function Installations({
  workspace,
  kind,
}: {
  workspace: string;
  kind: string;
}) {
  const [query, setQuery] = useState('');
  const [page, setPage] = useState<{
    action: string;
    offset: number;
    entries: Row[];
    history: unknown[];
  }>();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  async function load(action: string, offset = 0, change?: Change) {
    if (
      change &&
      !window.confirm(
        'Confirm ' +
          change.operation +
          ' for this exact revision? Uninstall removes the unchanged private copy. Detach preserves local versions.',
      )
    )
      return;
    setBusy(true);
    try {
      const response = await fetch('/api/ai/library', {
        method: 'POST',
        cache: 'no-store',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workspace_id: workspace,
          kind,
          operation: 'installations',
          action,
          query,
          offset,
          change: change
            ? {
                ...change,
                id: crypto.randomUUID(),
                copy_id: change.copy_id ?? crypto.randomUUID(),
                consent: true,
              }
            : undefined,
        }),
      });
      if (!response.ok) throw Error();
      const { data } = await response.json();
      setPage({ ...data, action, offset });
      setMessage(
        change ? 'Decision saved. See My projects for private copies.' : '',
      );
    } catch {
      setPage(undefined);
      setMessage(
        'Listing unavailable or changed. Refresh installations before retrying.',
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <details>
      <summary>Find templates and manage installations</summary>
      <p>
        Review all instructions and tool inputs. Copies are private and inert.
        No credentials, permissions or execution grants transfer.
      </p>
      <fieldset disabled={busy}>
        <legend>Workspace templates</legend>
        <label>
          Title, project or copy ID
          <input
            maxLength={80}
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setPage(undefined);
            }}
          />
        </label>
        <button type="button" onClick={() => void load('catalog')}>
          Search published templates
        </button>
        <button type="button" onClick={() => void load('installed')}>
          My installations
        </button>
        <p role="status">{message}</p>
        {page && (
          <>
            {!page.entries.length && <p>No matches.</p>}
            {page.entries.map((row, i) => (
              <details key={i}>
                <summary>
                  {row.publication?.title ?? row.installation?.copy_id} ·{' '}
                  {row.compatibility}
                </summary>
                {row.installation && (
                  <p>
                    Installed v{row.installation.source_revision} ·{' '}
                    {row.installation.copy_id}
                  </p>
                )}
                {row.changed && (
                  <p>
                    Private edits or publication detected. Detach keeps all
                    revisions.
                  </p>
                )}
                <p>Required capabilities · {row.permissions.join(', ')}</p>
                {row.publication && (
                  <pre
                    style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}
                  >
                    {JSON.stringify(row.publication, null, 2)}
                  </pre>
                )}
                {row.actions.map((c) => (
                  <button
                    type="button"
                    key={c.operation}
                    onClick={() => void load(page.action, page.offset, c)}
                  >
                    {c.operation} v{c.source_revision}
                  </button>
                ))}
              </details>
            ))}
            {page.offset > 0 && (
              <button
                type="button"
                onClick={() => void load(page.action, page.offset - 10)}
              >
                Previous
              </button>
            )}
            {page.entries.length === 10 && page.offset < 30000 && (
              <button
                type="button"
                onClick={() => void load(page.action, page.offset + 10)}
              >
                Next
              </button>
            )}
            <details>
              <summary>Installation history</summary>
              <pre>{JSON.stringify(page.history, null, 2)}</pre>
            </details>
          </>
        )}
      </fieldset>
    </details>
  );
}
