'use client';

import { useState } from 'react';
import EntitlementsPanel from './entitlements-panel';

type Offer = {
  label: string;
  change: {
    action: string;
    invoice_id?: string;
    quote_id?: string;
    document_id?: string;
  };
};
type Ledger = {
  revision: number;
  members: number;
  reporting: boolean;
  entitled: boolean;
  can_edit: boolean;
  current_plan: {
    name: string;
    seats: number;
    tax_label: string;
    rate_minor: number;
    tax_bps: number;
    currency: string;
  } | null;
  invoices: {
    id: string;
    state: string;
    snapshot: { month: string; currency: string; total_minor: string };
  }[];
  actions: Offer[];
  history: unknown[];
};

export default function BillingPanel({ workspace }: { workspace: string }) {
  const [ledger, setLedger] = useState<Ledger>();
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');
  const [selected, setSelected] = useState<Offer>();
  async function load(fields?: FormData) {
    if (busy) return;
    setBusy(true);
    setNotice('');
    try {
      const change =
        fields && selected && ledger
          ? {
              ...selected.change,
              id: crypto.randomUUID(),
              consent: true,
              revision: ledger.revision,
              ...(selected.change.action === 'subscribe'
                ? {
                    tax_label: fields.get('label'),
                    tax_bps: Number(fields.get('tax')),
                    rate_minor: Number(fields.get('rate')),
                  }
                : {}),
            }
          : undefined;
      const res = await fetch('/api/ai/billing', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        cache: 'no-store',
        body: JSON.stringify({ workspace_id: workspace, change }),
      });
      if (!res.ok) throw Error();
      setLedger((await res.json()).data);
      setNotice(
        change
          ? 'Recorded in internal billing history.'
          : 'Internal billing loaded.',
      );
    } catch {
      setLedger(undefined);
      setNotice(
        'Action unconfirmed. Read the latest ledger before submitting another change.',
      );
    } finally {
      setSelected(undefined);
      setBusy(false);
    }
  }
  const plan = ledger?.current_plan;
  return (
    <details>
      <summary>Internal plans and invoices</summary>
      <EntitlementsPanel key={workspace} workspace={workspace} />
      <p>
        Internal allocation only. No payment is due. Create a seat estimate
        against a closed statement before selecting terms. Rates are workspace
        inputs.
      </p>
      <button type="button" onClick={() => void load()} disabled={busy}>
        Refresh billing
      </button>
      <p role="status">{notice}</p>
      {ledger && (
        <>
          <p>
            Revision {ledger.revision} · {ledger.members} active members ·
            Invoicing {ledger.entitled ? 'enabled' : 'inactive'}
          </p>
          {plan && (
            <p>
              {plan.name} · {plan.seats} seats · {plan.rate_minor}{' '}
              {plan.currency} minor units per million tokens · {plan.tax_label}{' '}
              {plan.tax_bps} basis points
            </p>
          )}
          {!ledger.reporting && <p>Enable monthly reporting to subscribe.</p>}
          {!ledger.can_edit && <p>Read only</p>}
          {ledger.invoices.map((row) => (
            <details key={row.id}>
              <summary>
                {row.snapshot.month} · {row.state} · {row.snapshot.total_minor}{' '}
                {row.snapshot.currency} minor units
              </summary>
              <pre style={{ whiteSpace: 'pre-wrap' }}>
                {JSON.stringify(row, null, 2)}
              </pre>
              <a
                download={'internal-' + row.id + '.json'}
                href={
                  'data:application/json,' +
                  encodeURIComponent(JSON.stringify(row))
                }
              >
                Export invoice
              </a>
            </details>
          ))}
          <details>
            <summary>Administrative history</summary>
            <pre style={{ whiteSpace: 'pre-wrap' }}>
              {JSON.stringify(ledger.history, null, 2)}
            </pre>
          </details>
          {ledger.can_edit && ledger.actions.length > 0 && (
            <label>
              Review action
              <select
                value={selected ? ledger.actions.indexOf(selected) : ''}
                disabled={busy}
                onChange={(e) =>
                  setSelected(
                    e.target.value === ''
                      ? undefined
                      : ledger.actions[Number(e.target.value)],
                  )
                }
              >
                <option value="">Choose an action</option>
                {ledger.actions.map((offer, i) => (
                  <option value={i} key={i}>
                    {offer.label}
                  </option>
                ))}
              </select>
            </label>
          )}
          {selected && (
            <form
              key={JSON.stringify(selected.change)}
              onSubmit={(e) => {
                e.preventDefault();
                void load(new FormData(e.currentTarget));
              }}
            >
              {selected.change.action === 'subscribe' && (
                <>
                  <label>
                    Internal tax label
                    <input name="label" required maxLength={80} />
                  </label>
                  <label>
                    Tax basis points
                    <input
                      name="tax"
                      type="number"
                      required
                      min={0}
                      max={10000}
                    />
                  </label>
                  <label>
                    Minor units per million verified tokens
                    <input
                      name="rate"
                      required
                      type="number"
                      min={0}
                      max={100000000}
                    />
                  </label>
                </>
              )}
              <label>
                <input type="checkbox" required /> Confirm {selected.label}
              </label>
              <button disabled={busy}>Record internal decision</button>
            </form>
          )}
        </>
      )}
    </details>
  );
}
