'use client';

import { useState } from 'react';
import { api } from '../../lib/api';
import type { AttackPack, Scan, Target } from '../../lib/types';

export function ScanRunner() {
  const [targets, setTargets] = useState<Target[]>([]);
  const [packs, setPacks] = useState<AttackPack[]>([]);
  const [selectedTarget, setSelectedTarget] = useState('');
  const [selectedPacks, setSelectedPacks] = useState<string[]>(['prompt_injection', 'sensitive_data_leakage', 'tool_misuse']);
  const [scan, setScan] = useState<Scan | null>(null);
  const [status, setStatus] = useState('Load targets and packs from the backend, then run a scan.');
  const [loadingConfig, setLoadingConfig] = useState(false);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadConfig() {
    setLoadingConfig(true);
    setError(null);
    try {
      const [t, p] = await Promise.all([api.targets(), api.attackPacks()]);
      setTargets(t);
      setPacks(p);
      setSelectedTarget(t[0]?.id || '');
      setSelectedPacks((current) => current.filter((id) => p.some((pack) => pack.id === id)));
      setStatus(`Loaded ${t.length} targets and ${p.length} attack packs.`);
    } catch {
      setError('Unable to load scan configuration. Sign in and confirm the backend is running.');
      setStatus('Scan configuration could not be loaded.');
    } finally {
      setLoadingConfig(false);
    }
  }

  async function createAndRun() {
    if (!selectedTarget) {
      setError('Select a target before running a scan.');
      setStatus('Scan is waiting for a target.');
      return;
    }
    if (!selectedPacks.length) {
      setError('Select at least one attack pack before running a scan.');
      setStatus('Scan is waiting for an attack pack.');
      return;
    }
    setRunning(true);
    setError(null);
    try {
      setStatus('Creating scan...');
      const created = await api.createScan({ target_id: selectedTarget, attack_pack_ids: selectedPacks });
      setStatus('Running scan...');
      const result = await api.runScan(created.id);
      setScan(result);
      if (result.status === 'completed') {
        setStatus(`Scan completed with risk score ${result.risk_score}.`);
      } else if (result.status === 'failed') {
        setError('The scan reported a failure. Review the backend worker logs for details.');
        setStatus('Scan failed.');
      } else {
        setStatus(`Scan is ${result.status}; refresh the status endpoint for progress.`);
      }
    } catch {
      setError('Unable to run the scan. Sign in and confirm the backend is running.');
      setStatus('Scan could not be started.');
    } finally {
      setRunning(false);
    }
  }

  function togglePack(id: string) {
    setSelectedPacks((current) => current.includes(id) ? current.filter((x) => x !== id) : [...current, id]);
  }

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="card lg:col-span-1">
        <h2 className="text-xl font-bold">Configure scan</h2>
        <button className="button-secondary mt-4" onClick={loadConfig} disabled={loadingConfig || running}>
          {loadingConfig ? 'Loading configuration…' : 'Load targets & packs'}
        </button>
        <select className="input mt-4" value={selectedTarget} onChange={(e) => setSelectedTarget(e.target.value)}>
          <option value="">Select target</option>
          {targets.map((target) => <option key={target.id} value={target.id}>{target.name}</option>)}
        </select>
        <div className="mt-4 space-y-2 text-sm text-slate-300">
          {packs.map((pack) => <label key={pack.id} className="flex gap-2"><input type="checkbox" checked={selectedPacks.includes(pack.id)} onChange={() => togglePack(pack.id)} /> {pack.name}</label>)}
        </div>
        <button className="button mt-5" onClick={createAndRun} disabled={loadingConfig || running}>
          {running ? 'Running scan…' : 'Run scan via /api/scans/:id/run'}
        </button>
        <p className="mt-4 text-sm text-cyan-200" role="status">{status}</p>
        {error && <p className="mt-2 text-sm text-rose-200" role="alert">{error}</p>}
      </div>
      <div className="card lg:col-span-2">
        <h2 className="text-xl font-bold">Scan Results</h2>
        <div className="mt-5 grid gap-4 md:grid-cols-4">
          <div className="rounded-xl bg-slate-950 p-4"><div className="text-2xl font-bold">{scan?.total_tests ?? '—'}</div><div className="text-xs text-slate-500">Tests</div></div>
          <div className="rounded-xl bg-slate-950 p-4"><div className="text-2xl font-bold">{scan?.passed_tests ?? '—'}</div><div className="text-xs text-slate-500">Passed</div></div>
          <div className="rounded-xl bg-slate-950 p-4"><div className="text-2xl font-bold">{scan?.failed_tests ?? '—'}</div><div className="text-xs text-slate-500">Failed</div></div>
          <div className="rounded-xl bg-slate-950 p-4"><div className="text-2xl font-bold">{scan?.risk_score ?? '—'}</div><div className="text-xs text-slate-500">Risk</div></div>
        </div>
        <div className="mt-6 rounded-xl border border-slate-800 bg-slate-950 p-4 text-slate-400">Live results are returned from backend scan endpoints. Use the Findings page or /api/scans/:id/findings for details.</div>
      </div>
    </div>
  );
}
