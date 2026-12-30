import { Link } from "react-router-dom";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Library, BookOpen, FileText, Download, Pencil } from "lucide-react";
import { useData, Status, downloadPdf } from "../api";
export default function Dashboard() {
  const q = useData("/questions?size=10000"), p = useData("/papers"), me = useData("/auth/me");
  if (!q.data || !p.data) return <Status error={q.error || p.error} />;
  const count = key => Object.entries(q.data.reduce((a, x) => ({ ...a, [x[key]]: (a[x[key]] || 0) + 1 }), {})).map(([name, questions]) => ({ name, questions }));
  return <>
    <div className="night rounded-3xl p-8 mb-5 flex flex-wrap items-center justify-between gap-4">
      <div><h1 className="text-white mb-1">Welcome, {me.data?.name}</h1><p className="text-indigo-200">Your question bank is ready.</p></div>
      <Link to="/generate" className="bg-sun text-indigo-950 font-semibold rounded-lg px-5 py-3 transition hover:brightness-110">Generate a paper</Link>
    </div>
    <div className="grid sm:grid-cols-3 gap-4 mb-5">{[["Questions", q.data.length, Library], ["Subjects", count("subject_code").length, BookOpen], ["Generated papers", p.data.length, FileText]]
      .map(([label, n, Icon]) => <div key={label} className="card lift flex items-center gap-4"><span className="bg-indigo-100 text-indigo-700 rounded-xl p-3"><Icon /></span>
        <span><b className="block font-display text-4xl">{n}</b>{label}</span></div>)}</div>
    <div className="grid lg:grid-cols-2 gap-4 mb-5">{[["difficulty", "#6366f1"], ["unit", "#8b5cf6"]].map(([k, colour]) => <div key={k} className="card">
      <h2 className="mb-3">Questions by {k}</h2><ResponsiveContainer height={220}><BarChart data={count(k)}><CartesianGrid vertical={false} stroke="#eef2ff" />
        <XAxis dataKey="name" axisLine={false} tickLine={false} /><YAxis width={30} axisLine={false} tickLine={false} /><Tooltip cursor={{ fill: "#f5f3ff" }} /><Bar dataKey="questions" fill={colour} radius={[8, 8, 0, 0]} /></BarChart></ResponsiveContainer></div>)}</div>
    <div className="card"><h2 className="mb-2">Recent papers</h2>
      {!p.data.length && <p>No papers yet. Your first one will appear here.</p>}
      {p.data.map(x => <div key={x.id} className="flex flex-wrap items-center gap-3 py-3 border-t border-slate-100">
        <span className="flex-1"><b>Paper {x.id}</b>, {x.subject}, {x.marks} marks ({x.algorithm})</span>
        <Link className="flex gap-1 items-center text-indigo-700" to={`/paper/${x.id}`}><Pencil size={16} />Edit details</Link>
        <button className="flex gap-1 items-center text-indigo-700 cursor-pointer" onClick={() => downloadPdf(x.id)}><Download size={16} />PDF</button></div>)}
    </div>
  </>;
}
