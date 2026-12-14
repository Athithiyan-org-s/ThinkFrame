'use client';

import { useState } from 'react';
import {
  boardAction,
  boardView,
  type BoardAction,
  type BoardView,
  type Version,
} from '@/lib/library';

export default function ProjectBoard({
  workspaceId,
  saved,
  copy,
}: {
  workspaceId: string;
  saved: Version | null;
  copy: (data: Version['content']) => void;
}) {
  const [data, setData] = useState<BoardView | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');
  const [name, setName] = useState('');
  const [member, setMember] = useState('');
  const [title, setTitle] = useState('');
  const [due, setDue] = useState('');
  const [assigned, setAssigned] = useState('');
  const current = data?.members ? data.boards[0] : undefined;
  const owner = current && current.owner_id === data?.actor_id;

  async function send(
    action: BoardAction['action'],
    fields: Partial<BoardAction> = {},
  ) {
    if (busy) return;
    setBusy(true);
    setNotice('');
    try {
      const command = boardAction.parse({
        board: current?.id,
        revision: current?.revision,
        ...fields,
        action,
        workspace_id: workspaceId,
        kind: 'artifact',
        operation: 'board',
      });
      const response = await fetch('/api/ai/library', {
        method: 'POST',
        cache: 'no-store',
        redirect: 'error',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(command),
        signal: AbortSignal.timeout(18000),
      });
      if (!response.ok) throw Error();
      const value = boardView.parse((await response.json()).data);
      setData(value);
      if (action === 'task') {
        setTitle('');
        setDue('');
      }
      if (action === 'read' || action === 'create')
        setName(value.boards[0].name);
      if (!value.members) {
        setAssigned('');
        setName('');
      }
      if (action === 'add') setMember('');
      setNotice(
        action === 'list' && !value.boards.length
          ? 'No projects yet.'
          : action === 'delete'
            ? 'Project removed.'
            : '',
      );
    } catch {
      setData(null);
      setNotice(
        'Project action unavailable. Reopen the board to refresh access and changes.',
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <details>
      <summary>Shared projects</summary>
      <fieldset disabled={busy}>
        <legend>Workspace team</legend>
        <button
          type="button"
          onClick={() =>
            void send('list', { board: undefined, revision: undefined })
          }
        >
          My boards
        </button>
        <label>
          Project name
          <input
            maxLength={80}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </label>
        {!current && (
          <button
            type="button"
            disabled={!name.trim()}
            onClick={() =>
              void send('create', { board: crypto.randomUUID(), title: name })
            }
          >
            Create project
          </button>
        )}
        <p role="status">{notice}</p>
        {!current &&
          data?.boards.map((row) => (
            <button
              type="button"
              key={row.id}
              onClick={() => void send('read', { board: row.id })}
            >
              {row.name}
            </button>
          ))}
        {current && data && (
          <>
            <h4>{current.name}</h4>
            <button type="button" onClick={() => void send('read')}>
              Refresh
            </button>
            {owner && (
              <>
                <button
                  type="button"
                  disabled={!name.trim()}
                  onClick={() => void send('rename', { title: name })}
                >
                  Rename
                </button>
                <label>
                  Workspace member ID
                  <input
                    value={member}
                    onChange={(e) => setMember(e.target.value)}
                  />
                </label>
                <button
                  type="button"
                  disabled={!member.trim()}
                  onClick={() => {
                    if (
                      confirm(
                        'Give this member access to all project tasks and shared versions?',
                      )
                    )
                      void send('add', { person: member.trim() });
                  }}
                >
                  Add member
                </button>
              </>
            )}
            <ul>
              {data.members?.map((id) => (
                <li key={id}>
                  {id} {id === current.owner_id && '· owner'}{' '}
                  {id === data.actor_id && '· you'}
                  {owner && id !== data.actor_id && (
                    <button
                      type="button"
                      onClick={() => {
                        if (
                          confirm(
                            'Remove this member and their shared versions? Their tasks return to you.',
                          )
                        )
                          void send('remove', { person: id });
                      }}
                    >
                      Remove
                    </button>
                  )}
                </li>
              ))}
            </ul>
            <h4>Tasks</h4>
            <label>
              Title
              <input
                value={title}
                maxLength={200}
                onChange={(e) => setTitle(e.target.value)}
              />
            </label>
            <label>
              Assign to
              <select
                value={assigned || data.actor_id}
                onChange={(e) => setAssigned(e.target.value)}
              >
                {data.members?.map((id) => (
                  <option key={id} value={id}>
                    {id === data.actor_id ? 'Me' : id}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Due date
              <input
                type="date"
                value={due}
                onChange={(e) => setDue(e.target.value)}
              />
            </label>
            <button
              type="button"
              disabled={!title.trim()}
              onClick={() =>
                void send('task', {
                  title,
                  person: assigned || data.actor_id,
                  due: due || undefined,
                })
              }
            >
              Add task
            </button>
            {(['planned', 'active', 'done'] as const).map((state) => (
              <section key={state}>
                <h5>{state}</h5>
                {data.tasks
                  ?.filter((t) => t.state === state)
                  .map((t) => (
                    <article key={t.id}>
                      <p>
                        {t.title} ·{' '}
                        {t.assigned === data.actor_id ? 'Me' : t.assigned}{' '}
                        {t.due && '· ' + t.due}
                      </p>
                      {(owner || t.assigned === data.actor_id) && (
                        <>
                          {(['planned', 'active', 'done'] as const)
                            .filter((next) => next !== state)
                            .map((next) => (
                              <button
                                key={next}
                                type="button"
                                onClick={() =>
                                  void send('move', { item: t.id, state: next })
                                }
                              >
                                Move to {next}
                              </button>
                            ))}
                          <button
                            type="button"
                            onClick={() => {
                              if (confirm('Remove this task?'))
                                void send('discard', { item: t.id });
                            }}
                          >
                            Discard
                          </button>
                        </>
                      )}
                    </article>
                  ))}
              </section>
            ))}
            <h4>Shared versions</h4>
            {saved && (
              <details>
                <summary>
                  Review saved version of {saved.title} · v{saved.revision}
                </summary>
                <pre style={{ whiteSpace: 'pre-wrap' }}>
                  {JSON.stringify(saved.content, null, 2)}
                </pre>
                <button
                  type="button"
                  onClick={() => {
                    if (
                      confirm(
                        'Share this saved version, title and project label with current and future project members? Copies may be retained.',
                      )
                    )
                      void send('share', {
                        item: saved.id,
                        version: saved.revision,
                        consent: true,
                      });
                  }}
                >
                  Share saved version
                </button>
              </details>
            )}
            {data.artifacts?.map((row) => (
              <details key={row.actor_id + row.id + row.revision}>
                <summary>
                  {row.title} · v{row.revision} · {row.actor_id}
                </summary>
                <pre style={{ whiteSpace: 'pre-wrap' }}>
                  {JSON.stringify(row.content, null, 2)}
                </pre>
                <button type="button" onClick={() => copy(row.content)}>
                  Copy into private editor
                </button>
                {row.actor_id !== data.actor_id &&
                  'text' in row.content &&
                  !data.edits?.some(
                    (edit) =>
                      edit.artifact === row.id &&
                      edit.author === row.actor_id &&
                      edit.proposer === data.actor_id,
                  ) && (
                    <details>
                      <summary>Suggest changes</summary>
                      <label>
                        Replacement for version {row.revision}
                        <textarea
                          defaultValue={row.content.text}
                          rows={8}
                          maxLength={12000}
                        />
                      </label>
                      <button
                        type="button"
                        onClick={(event) => {
                          const replacement = event.currentTarget
                            .closest('details')
                            ?.querySelector('textarea')?.value;
                          if (
                            replacement?.trim() &&
                            confirm(
                              'Share this proposed replacement with the author? They may publish it to this board.',
                            )
                          )
                            void send('propose', {
                              item: row.id,
                              person: row.actor_id,
                              version: row.revision,
                              replacement,
                              consent: true,
                            });
                        }}
                      >
                        Propose replacement
                      </button>
                    </details>
                  )}
                {data.edits
                  ?.filter(
                    (edit) =>
                      edit.author === row.actor_id &&
                      edit.artifact === row.id &&
                      edit.version === row.revision,
                  )
                  .map((edit) => (
                    <article key={edit.id}>
                      <h5>
                        Proposed by{' '}
                        {edit.proposer === data.actor_id
                          ? 'you'
                          : edit.proposer}
                      </h5>
                      <pre
                        style={{
                          whiteSpace: 'pre-wrap',
                          overflowWrap: 'anywhere',
                        }}
                      >
                        {edit.replacement}
                      </pre>
                      {edit.author === data.actor_id && (
                        <button
                          type="button"
                          onClick={() => {
                            if (
                              confirm(
                                'Save this as your next private version and share it with all board members? Other proposals for this version will close.',
                              )
                            )
                              void send('accept', {
                                item: edit.id,
                                consent: true,
                              });
                          }}
                        >
                          Accept and share new version
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={() =>
                          void send('dismiss', { item: edit.id, consent: true })
                        }
                      >
                        {edit.author === data.actor_id
                          ? 'Reject proposal'
                          : 'Withdraw proposal'}
                      </button>
                    </article>
                  ))}
                {(owner || row.actor_id === data.actor_id) && (
                  <button
                    type="button"
                    onClick={() =>
                      void send('withdraw', {
                        item: row.id,
                        person: row.actor_id,
                      })
                    }
                  >
                    Withdraw
                  </button>
                )}
              </details>
            ))}
            {owner && (
              <button
                type="button"
                onClick={() => {
                  if (
                    confirm(
                      'Delete this board, all tasks and sharing links? Private versions remain.',
                    )
                  )
                    void send('delete');
                }}
              >
                Delete board
              </button>
            )}
          </>
        )}
      </fieldset>
    </details>
  );
}
