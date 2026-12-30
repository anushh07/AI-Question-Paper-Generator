import { useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { api, message } from "../api";
export default function Compare() {
  const [rows, setRows] = useState(), [busy, setBusy] = useState(false), [error, setError] = useState("");
  const run = () => { setBusy(true); setError(""); api.post("/compare", { sections: { 2: 5, 5: 6, 10: 3 } }).then(r => setRows(r.data)).catch(e => setError(message(e))).finally(() => setBusy(false)); };
  return <>
    <h1>Compare algorithms</h1>
    <p className="mb-3">Runs all four on the same question bank: CS301, 70 marks, 14 questions.</p>
    <button className="btn" onClick={run} disabled={busy}>{busy ? "Running…" : "Run comparison"}</button>
    <p role="alert" className="text-red-700">{error}</p>
    {rows && <div className="card mt-4 overflow-x-auto">
      <ResponsiveContainer height={240}><BarChart data={rows}><XAxis dataKey="algorithm" /><YAxis domain={[0, 100]} width={35} /><Tooltip /><Bar dataKey="satisfaction" fill="#7c3aed" /></BarChart></ResponsiveContainer>
      <table className="w-full"><tbody><tr><th>Algorithm</th><th>Match %</th><th>Time (ms)</th><th>Topic diversity</th><th>Search finished</th></tr>
        {rows.map(r => <tr key={r.algorithm}><td>{r.algorithm}</td><td>{r.satisfaction ?? "Failed"}</td><td>{r.time_ms}</td><td>{r.diversity}</td><td>{r.search_completed == null ? "Not a search" : r.search_completed ? "Yes" : "No"}</td></tr>)}
      </tbody></table></div>}
  </>;
}
