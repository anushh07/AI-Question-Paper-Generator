import { useState } from "react";
import { useForm } from "react-hook-form";
import PaperSheet from "./PaperSheet";
import { api, message, downloadPdf } from "../api";
const defaults = { subject_code: "CS301", sections: { m2: 5, m5: 6, m10: 3 }, algorithm: "hybrid", strict: false,
  difficulty: { Easy: 30, Medium: 50, Hard: 20 }, unit: { u1: 20, u2: 20, u3: 20, u4: 20, u5: 20 },
  bloom: { Remember: 10, Understand: 20, Apply: 30, Analyze: 20, Evaluate: 10, Create: 10 } };
const steps = ["Paper", "Distribution", "Algorithm"];
export default function Generate() {
  const { register, handleSubmit, watch } = useForm({ defaultValues: defaults });
  const [step, setStep] = useState(0), [result, setResult] = useState(), [error, setError] = useState(""), [busy, setBusy] = useState(false);
  const submit = async v => {
    setBusy(true); setError(""); setResult();
    const strip = o => Object.fromEntries(Object.entries(o).map(([k, n]) => [k.slice(1), n]));
    const unit = strip(v.unit), sections = strip(v.sections);
    const total_marks = Object.entries(sections).reduce((a, [m, n]) => a + m * n, 0), num_questions = Object.values(sections).reduce((a, n) => a + n, 0);
    try { setResult({ ...(await api.post("/papers/generate", { ...v, unit, sections, total_marks, num_questions })).data, total: total_marks, subject: v.subject_code }); }
    catch (e) { setError(message(e)); }
    setBusy(false);
  };
  return <>
    <h1>Generate a paper</h1>
    <ol className="flex flex-wrap gap-2 mb-4">{steps.map((s, i) => <li key={s}><button onClick={() => setStep(i)}
      className={`flex gap-2 rounded-full border px-4 py-1.5 cursor-pointer transition ${i === step ? "bg-indigo-600 text-white border-indigo-600" : "bg-white border-slate-200"}`}><b>{i < step ? "✓" : i + 1}</b>{s}</button></li>)}</ol>
    <form onSubmit={handleSubmit(submit)} className="card max-w-3xl">
      <div className={step === 0 ? "grid sm:grid-cols-3 gap-3" : "hidden"}>
        <label>Subject code<input className="input" {...register("subject_code")} /></label>
        {[["m2", "A", 2], ["m5", "B", 5], ["m10", "C", 10]].map(([k, name, marks]) => <label key={k}>Section {name} ({marks} marks)
          <input className="input" type="number" min="0" {...register(`sections.${k}`, { valueAsNumber: true })} /></label>)}
        <p className="sm:col-span-3">{Object.values(watch("sections")).reduce((a, n) => a + (n || 0), 0)} questions, {Object.entries(watch("sections")).reduce((a, [k, n]) => a + k.slice(1) * (n || 0), 0)} marks</p>
      </div>
      <div className={step === 1 ? "space-y-4" : "hidden"}>{["difficulty", "unit", "bloom"].map(d => <fieldset key={d}>
        <legend className="capitalize">{d} (total {Object.values(watch(d)).reduce((a, b) => a + (b || 0), 0)}%, must be 100)</legend>
        <div className="grid grid-cols-3 sm:grid-cols-6 gap-2">{Object.keys(defaults[d]).map(k => <label key={k}>{d === "unit" ? `Unit ${k.slice(1)}` : k}
          <input className="input" type="number" min="0" {...register(`${d}.${k}`, { valueAsNumber: true })} /></label>)}</div></fieldset>)}</div>
      <div className={step === 2 ? "space-y-3" : "hidden"}>
        <label>Algorithm<select className="input capitalize" {...register("algorithm")}>{["hybrid", "backtracking", "greedy", "randomization"].map(a => <option key={a}>{a}</option>)}</select></label>
        <label className="flex gap-2"><input type="checkbox" {...register("strict")} />Reject papers more than 10 points off any target</label>
      </div>
      <div className="flex gap-3 mt-5">
        {step > 0 && <button key="back" type="button" onClick={() => setStep(step - 1)}>Back</button>}
        {step < 2 ? <button key="next" type="button" className="btn" onClick={() => setStep(step + 1)}>Next</button>
          : <button key="go" className="btn" disabled={busy}>{busy ? "Generating…" : result ? "Regenerate paper" : "Generate paper"}</button>}
      </div>
    </form>
    <p role="alert" className="text-red-700 mt-3">{error}</p>
    {result && <>
      <p className="my-4">Saved as paper {result.id}. Constraint match {result.satisfaction}%, {result.time_ms} ms.
        {result.search_completed === false && " Search limit reached, so this may not be the best paper."}</p>
      <PaperSheet key={result.id} id={result.id} />
    </>}
  </>;
}
