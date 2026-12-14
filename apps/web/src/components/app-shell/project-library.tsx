'use client';
import Installations from './installations';

import ArtifactDelivery from './artifact-delivery';
import ProjectBoard from './project-board';
import { useState } from 'react';
import {
  contentSchema,
  libraryCommand,
  versions,
  type LibraryCommand,
  type Version,
} from '@/lib/library';

export default function ProjectLibrary({
  workspaceId,
  kind,
  read,
  open,
  disabled,
}: {
  workspaceId: string;
  kind: Version['kind'];
  read: () => Version['content'];
  open: (content: Version['content']) => void;
  disabled: boolean;
}) {
  const scope = { workspace_id: workspaceId, kind };
  const [title, setTitle] = useState('');
  const [project, setProject] = useState('Personal');
  const [base, setBase] = useState<Version | null>(null);
  const [rows, setRows] = useState<Version[]>([]);
  const [page, setPage] = useState<Extract<
    LibraryCommand,
    { offset?: number }
  > | null>(null);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  async function request(build: () => LibraryCommand) {
    setBusy(true);
    try {
      const cmd = libraryCommand.parse(build());
      const response = await fetch('/api/ai/library', {
        method: 'POST',
        body: JSON.stringify(cmd),
        cache: 'no-store',
        headers: { 'Content-Type': 'application/json' },
        signal: AbortSignal.timeout(18000),
      });
      if (!response.ok) {
        setMessage(
          response.status === 409
            ? 'Version changed. Open the latest copy before editing.'
            : 'Operation unconfirmed. Refresh your library. Publishing requires an administrator.',
        );
        return;
      }
      const data = versions.parse((await response.json()).data);
      if (
        cmd.operation === 'history' ||
        cmd.operation === 'browse' ||
        cmd.operation === 'market'
      ) {
        setPage(cmd);
        setRows(data);
        setMessage(data.length ? '' : 'No items on this page.');
      } else {
        setPage(null);
        setRows([]);
        if (cmd.operation === 'save' && data[0]) setBase(data[0]);
        if (cmd.operation === 'delete') setBase(null);
        setMessage('Library updated. Browse to see the latest versions.');
      }
    } catch {
      setMessage('Check the content and refresh the library before retrying.');
    } finally {
      setBusy(false);
    }
  }

  async function importFile(file: File) {
    try {
      if (file.size > 65536) throw Error();
      const content = contentSchema.parse(JSON.parse(await file.text()));
      if (
        kind !==
        ('plan' in content
          ? 'workflow'
          : 'objective' in content
            ? 'agent'
            : 'artifact')
      )
        throw Error();
      open(content);
      setBase(null);
      setMessage('Imported into the editor. Review before saving or running.');
    } catch {
      setMessage('Choose a valid ThinkFrame export up to 64 KiB.');
    }
  }

  return (
    <details>
      <summary>Project library · {kind} versions</summary>
      <fieldset disabled={disabled || busy}>
        <legend>Private local storage</legend>
        {kind !== 'artifact' && (
          <Installations
            key={kind + workspaceId}
            kind={kind}
            workspace={workspaceId}
          />
        )}
        {kind === 'artifact' && (
          <ArtifactDelivery
            key={workspaceId}
            workspaceId={workspaceId}
            saved={base}
          />
        )}
        {kind === 'artifact' && (
          <ProjectBoard
            workspaceId={workspaceId}
            saved={base}
            copy={(content) => {
              setBase(null);
              open(content);
            }}
          />
        )}
        <label>
          Project
          <input
            value={project}
            maxLength={80}
            onChange={(event) => setProject(event.target.value)}
          />
        </label>
        <label>
          Title
          <input
            value={title}
            maxLength={100}
            onChange={(event) => setTitle(event.target.value)}
          />
        </label>
        <button
          type="button"
          onClick={() =>
            void request(() => ({
              ...scope,
              operation: 'save',
              id: crypto.randomUUID(),
              revision: 0,
              title,
              project,
              content: read(),
            }))
          }
        >
          Save new copy
        </button>
        {base && (
          <button
            type="button"
            onClick={() =>
              void request(() => ({
                ...scope,
                operation: 'save',
                id: base.id,
                revision: base.revision,
                title,
                project,
                content: read(),
              }))
            }
          >
            Save revision of {base.title} v{base.revision}
          </button>
        )}
        <label>
          Import JSON
          <input
            type="file"
            accept=".json"
            onChange={(event) => {
              const file = event.target.files?.[0];
              event.target.value = '';
              if (file) void importFile(file);
            }}
          />
        </label>
        <button
          type="button"
          onClick={() =>
            void request(() => ({ ...scope, operation: 'browse' }))
          }
        >
          My projects
        </button>
        {kind !== 'artifact' && (
          <button
            type="button"
            onClick={() =>
              void request(() => ({ ...scope, operation: 'market' }))
            }
          >
            Workspace marketplace
          </button>
        )}
        <p role="status">{message}</p>
        {rows.map((row) => (
          <details key={row.actor_id + row.id + row.revision}>
            <summary>
              {row.project} / {row.title} · v{row.revision}
              {row.published ? ' · published' : ''}
            </summary>
            <pre style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>
              {JSON.stringify(row.content, null, 2)}
            </pre>
            <a
              download={'thinkframe-' + kind + '.json'}
              href={
                'data:application/json,' +
                encodeURIComponent(JSON.stringify(row.content))
              }
            >
              Export
            </a>
            {page?.operation === 'market' ? (
              <button
                type="button"
                onClick={() => {
                  setTitle(row.title);
                  void request(() => ({
                    ...scope,
                    operation: 'save',
                    id: crypto.randomUUID(),
                    revision: 0,
                    project,
                    title: row.title,
                    content: row.content,
                  }));
                }}
              >
                Install private copy
              </button>
            ) : (
              <>
                <button
                  type="button"
                  onClick={() => {
                    setBase(page?.operation === 'history' ? null : row);
                    setTitle(row.title);
                    setProject(row.project);
                    open(row.content);
                    setMessage('Loaded into the editor. Nothing has run.');
                  }}
                >
                  Load into editor
                </button>
                {page?.operation === 'browse' && (
                  <>
                    <button
                      type="button"
                      onClick={() =>
                        void request(() => ({
                          ...scope,
                          operation: 'history',
                          id: row.id,
                        }))
                      }
                    >
                      Version history
                    </button>
                    {kind !== 'artifact' && (
                      <>
                        <button
                          type="button"
                          onClick={() => {
                            if (
                              confirm(
                                'Publish all displayed inputs, title and project to active workspace members? Installed copies can be retained.',
                              )
                            )
                              void request(() => ({
                                ...scope,
                                operation: 'publish',
                                id: row.id,
                                revision: row.revision,
                              }));
                          }}
                        >
                          Publish this version
                        </button>
                        <button
                          type="button"
                          onClick={() =>
                            void request(() => ({
                              ...scope,
                              operation: 'withdraw',
                              id: row.id,
                              revision: row.revision,
                            }))
                          }
                        >
                          Withdraw listing
                        </button>
                      </>
                    )}
                    <button
                      type="button"
                      onClick={() => {
                        if (
                          confirm(
                            'Permanently remove every version and listing of this item?',
                          )
                        )
                          void request(() => ({
                            ...scope,
                            operation: 'delete',
                            id: row.id,
                            revision: row.revision,
                          }));
                      }}
                    >
                      Delete all versions
                    </button>
                  </>
                )}
              </>
            )}
          </details>
        ))}
        {page && (
          <>
            <button
              type="button"
              disabled={!page.offset}
              onClick={() =>
                void request(() => ({
                  ...page,
                  offset: Math.max(0, (page.offset ?? 0) - 30),
                }))
              }
            >
              Previous
            </button>
            <button
              type="button"
              disabled={rows.length < 30}
              onClick={() =>
                void request(() => ({
                  ...page,
                  offset: (page.offset ?? 0) + 30,
                }))
              }
            >
              Next
            </button>
          </>
        )}
      </fieldset>
    </details>
  );
}
