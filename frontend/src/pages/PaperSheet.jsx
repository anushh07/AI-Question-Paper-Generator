import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { useParams } from "react-router-dom";
import { api, message, downloadPdf, Status } from "../api";
const fields = { college: "College name", exam: "Examination name", course: "Course", specialization: "Specialization", year: "Year", semester: "Semester",
  subject_name: "Subject name", subject_code: "Subject code", date: "Date", day: "Day", duration: "Duration", instructions: "Instructions" };
export default function PaperSheet({ id }) {
  const { register, handleSubmit, reset, watch, setValue } = useForm();
  const [paper, setPaper] = useState(), [note, setNote] = useState("");
  useEffect(() => { api.get(`/papers/${id}`).then(r => { setPaper(r.data); reset(r.data.header); }).catch(e => setNote(message(e))); }, [id]);
  const values = watch();
  if (!paper) return <Status error={note} />;
  const h = { ...paper.header, ...values };
  const save = v => api.put(`/papers/${id}/header`, v).then(() => { setNote("Details saved"); return true; }).catch(e => { setNote(message(e)); return false; });
  const fillDay = e => e.target.value && setValue("day", new Date(e.target.value).toLocaleDateString("en-IN", { weekday: "long", timeZone: "UTC" }));
  const questions = [...paper.questions].sort((a, b) => a.marks - b.marks || a.unit - b.unit || a.id - b.id);
  return <>
    <form onSubmit={handleSubmit(save)} className="card max-w-3xl grid sm:grid-cols-3 gap-3 mb-4">
      {Object.entries(fields).map(([k, label]) => k === "instructions"
        ? <label key={k} className="sm:col-span-3">{label}<textarea className="input" rows={2} {...register(k)} /></label>
        : <label key={k} className={k === "college" ? "sm:col-span-3" : ""}>{label}
          <input className="input" type={k === "date" ? "date" : "text"} {...register(k, k === "date" ? { onChange: fillDay } : {})} /></label>)}
      <div className="sm:col-span-3 flex flex-wrap gap-3 items-center">
        <button className="btn">Save details</button>
        <button type="button" className="btn" onClick={handleSubmit(async v => { if (await save(v)) downloadPdf(id); })}>Save and download PDF</button>
        <span role="status">{note}</span>
      </div>
    </form>
    <article className="bg-white border border-slate-200 shadow-xl shadow-indigo-100 max-w-3xl p-6 sm:p-12 font-serif text-lg">
      <header className="text-center border-b-2 border-slate-800 pb-3">
        <h2 className="font-serif text-2xl font-semibold">{h.college}</h2>
        <p>{h.exam}</p>
        <p>{[h.course, h.specialization, h.year && `Year: ${h.year}`, h.semester && `Semester: ${h.semester}`].filter(Boolean).join(", ")}</p>
        <p>Subject: {h.subject_name} ({h.subject_code})</p>
        <p className="flex flex-wrap justify-center gap-x-6"><span>Date: {h.date ? h.date.split("-").reverse().join("-") : "________"}</span>
          <span>Day: {h.day || "________"}</span><span>Duration: {h.duration}</span><span>Maximum marks: {paper.marks}</span></p>
      </header>
      <p className="mt-3 whitespace-pre-line">Instructions: {h.instructions}</p>
      {[["A", 0, 2], ["B", 2, 5], ["C", 5, Infinity]].map(([name, low, high]) => {
        const qs = questions.filter(q => q.marks > low && q.marks <= high);
        return qs.length > 0 && <section key={name}><h3 className="text-center font-semibold mt-6 mb-2">Section {name}</h3>
          {qs.map(q => <p key={q.id} className="flex gap-3 py-1"><span>{questions.indexOf(q) + 1}.</span><span className="flex-1">{q.text} (Unit {q.unit})</span><span>[{q.marks}]</span></p>)}</section>;
      })}
    </article>
  </>;
}
export function SavedPaper() {
  const { id } = useParams();
  return <><h1>Edit paper {id}</h1><PaperSheet key={id} id={id} /></>;
}
