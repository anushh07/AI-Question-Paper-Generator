import { useState } from "react";
import { useForm } from "react-hook-form";
import { api, message, useData, Status } from "../api";
const blank = { subject_code: "CS301", unit: 1, text: "", question_type: "Short", marks: 5, difficulty: "Medium", bloom: "Apply", topic: "" };
const choices = { difficulty: ["Easy", "Medium", "Hard"], bloom: ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"] };
export default function Questions() {
  const { data, error, load } = useData("/questions?size=10000");
  const { register, handleSubmit, reset } = useForm({ defaultValues: blank });
  const [editing, setEditing] = useState(null), [search, setSearch] = useState(""), [filters, setFilters] = useState({}), [note, setNote] = useState("");
  if (!data) return <Status error={error} />;
  const done = text => { setNote(text); setEditing(null); reset(blank); load(); };
  const save = v => (editing ? api.put(`/questions/${editing}`, v) : api.post("/questions", v))
    .then(() => done(editing ? "Question saved" : "Question added")).catch(e => setNote(message(e)));
  const remove = id => confirm("Delete this question?") && api.delete(`/questions/${id}`).then(() => done("Question deleted")).catch(e => setNote(message(e)));
  const rows = data.filter(q => q.text.toLowerCase().includes(search.toLowerCase()) && Object.entries(filters).every(([k, v]) => !v || String(q[k]) === v));
  return <>
    <h1>Question bank</h1>
    <form onSubmit={handleSubmit(save)} className="card grid sm:grid-cols-4 gap-3 mb-4">
      {Object.keys(blank).map(k => <label key={k} className={`capitalize ${k === "text" ? "sm:col-span-4" : ""}`}>{k.replace("_", " ")}
        {choices[k] ? <select className="input" {...register(k)}>{choices[k].map(o => <option key={o}>{o}</option>)}</select>
          : <input className="input" required type={typeof blank[k] === "number" ? "number" : "text"} min="1" {...register(k, { valueAsNumber: typeof blank[k] === "number" })} />}</label>)}
      <button className="btn">{editing ? "Save question" : "Add question"}</button>
      {editing && <button type="button" onClick={() => done("")}>Cancel</button>}
    </form>
    <p role="status" className="mb-3">{note}</p>
    <div className="grid sm:grid-cols-6 gap-2 mb-3">
      <input className="input" placeholder="Search questions" onChange={e => setSearch(e.target.value)} />
      {["subject_code", "unit", "difficulty", "marks", "bloom"].map(k => <select key={k} className="input" aria-label={k} onChange={e => setFilters({ ...filters, [k]: e.target.value })}>
        <option value="">Any {k.replace("_", " ")}</option>{[...new Set(data.map(q => q[k]))].map(o => <option key={o}>{o}</option>)}</select>)}
    </div>
    <div className="card overflow-x-auto"><table className="w-full"><tbody>
      <tr><th>Question</th><th>Unit</th><th>Marks</th><th>Difficulty</th><th>Bloom</th><th /></tr>
      {rows.map(q => <tr key={q.id}><td>{q.text}</td><td>{q.unit}</td><td>{q.marks}</td><td><span className={`rounded-full px-3 py-0.5 text-sm ${{ Easy: "bg-emerald-100 text-emerald-800", Medium: "bg-amber-100 text-amber-800", Hard: "bg-rose-100 text-rose-800" }[q.difficulty]}`}>{q.difficulty}</span></td><td>{q.bloom}</td>
        <td className="whitespace-nowrap"><button className="text-indigo-700 mr-3" onClick={() => { setEditing(q.id); reset(q); scrollTo(0, 0); }}>Edit</button>
          <button className="text-red-700" onClick={() => remove(q.id)}>Delete</button></td></tr>)}
    </tbody></table>{!rows.length && <p>No questions match these filters.</p>}</div>
  </>;
}
