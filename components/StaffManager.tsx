"use client";

import { useCallback, useEffect, useState } from 'react';
import { Trash2, UserPlus } from 'lucide-react';
import { ApiError, ownerAppoint, ownerRevoke, ownerStaff, type StaffMember, type StaffPermission } from '@/lib/apiClient';

const input = 'bg-retro-bg border-2 border-retro-green/40 px-2 py-1.5 text-sm focus:border-retro-green outline-none min-w-0';
const btn = 'border-2 border-retro-green/60 px-3 py-1.5 text-xs uppercase tracking-widest hover:bg-retro-green hover:text-retro-bg disabled:opacity-40';

/** Owner only: appoint admins and choose exactly what each of them may do. The server enforces all of it. */
export function StaffManager() {
  const [admins, setAdmins] = useState<StaffMember[]>([]);
  const [catalogue, setCatalogue] = useState<Record<string, string>>({});
  const [username, setUsername] = useState('');
  const [picked, setPicked] = useState<StaffPermission[]>([]);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');

  const load = useCallback(async () => {
    try { const r = await ownerStaff(); setAdmins(r.admins); setCatalogue(r.permissions); setErr(''); }
    catch (e) { setErr(e instanceof ApiError ? e.message : "Couldn't load the staff list."); }
  }, []);
  useEffect(() => { void load(); }, [load]);

  async function run(fn: () => Promise<StaffMember[]>) {
    setBusy(true); setErr('');
    try { setAdmins(await fn()); } catch (e) { setErr(e instanceof ApiError ? e.message : 'That did not work.'); } finally { setBusy(false); }
  }
  const toggle = (p: StaffPermission, list: StaffPermission[]) => (list.includes(p) ? list.filter((x) => x !== p) : [...list, p]);
  const perms = Object.keys(catalogue) as StaffPermission[];

  return (
    <div className="space-y-3 border-t border-retro-green/20 pt-3">
      <p className="flex items-center gap-2 text-xs uppercase tracking-widest opacity-70"><UserPlus size={14} /> Staff you have appointed</p>
      {err && <p className="text-xs text-retro-alert" role="alert">{err}</p>}
      {admins.length === 0 && <p className="text-xs opacity-60">None yet.</p>}
      <ul className="space-y-2">
        {admins.map((a) => (
          <li key={a.user_id} className="border border-retro-green/30 p-2 space-y-1.5">
            <div className="flex items-center justify-between gap-2">
              <p className="text-xs uppercase tracking-widest">{a.name} <span className="opacity-50">#{a.user_id}</span></p>
              <button className={btn} disabled={busy} aria-label={`Remove ${a.name}`} onClick={() => run(async () => (await ownerRevoke(a.user_id)).admins)}><Trash2 size={12} /></button>
            </div>
            <div className="flex flex-wrap gap-x-3 gap-y-1">
              {perms.map((p) => (
                <label key={p} className="text-[11px] flex items-center gap-1">
                  <input type="checkbox" checked={a.perms.includes(p)} disabled={busy || (a.perms.length === 1 && a.perms.includes(p))}
                    onChange={() => run(async () => (await ownerAppoint(a.name ?? '', toggle(p, a.perms))).admins)} /> {catalogue[p]}
                </label>
              ))}
            </div>
          </li>
        ))}
      </ul>

      <div className="space-y-2 border border-retro-green/30 p-2">
        <p className="text-[11px] uppercase tracking-wide opacity-70">Appoint someone</p>
        <input className={`${input} w-full`} placeholder="Player username" value={username} onChange={(e) => setUsername(e.target.value)} autoCapitalize="none" aria-label="Username to appoint" />
        <div className="flex flex-wrap gap-x-3 gap-y-1">
          {perms.map((p) => (
            <label key={p} className="text-[11px] flex items-center gap-1"><input type="checkbox" checked={picked.includes(p)} onChange={() => setPicked((c) => toggle(p, c))} /> {catalogue[p]}</label>
          ))}
        </div>
        <button className={btn} disabled={busy || !username.trim() || picked.length === 0}
          onClick={() => run(async () => { const r = await ownerAppoint(username.trim(), picked); setUsername(''); setPicked([]); return r.admins; })}>Appoint</button>
        <p className="text-[11px] opacity-60">Staff can use only what you tick. They can't appoint anyone or see this list.</p>
      </div>
    </div>
  );
}
