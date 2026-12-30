import { useState } from "react";
import { useForm } from "react-hook-form";
import { Eye, EyeOff, Shuffle, Scale, FileDown } from "lucide-react";
import { api, message } from "../api";
const features = [[Shuffle, "Four algorithms", "Randomization, greedy, backtracking and hybrid"],
  [Scale, "Balanced papers", "Targets for difficulty, units and Bloom’s levels"], [FileDown, "Ready to print", "Three sections, an editable header and PDF"]];
export default function Login() {
  const [isNew, setNew] = useState(false), [show, setShow] = useState(false), [error, setError] = useState("");
  const { register, handleSubmit } = useForm({ shouldUnregister: true });
  const submit = v => api.post(isNew ? "/auth/register" : "/auth/login", v)
    .then(r => { sessionStorage.token = r.data.token; location.reload(); }).catch(e => setError(message(e)));
  return <main className="min-h-screen grid lg:grid-cols-2">
    <section className="night flex flex-col justify-center gap-6 p-8 lg:p-16">
      <p className="text-sun font-semibold">Rungta College of Engineering and Technology, Bhilai</p>
      <h1 className="rise text-white text-4xl lg:text-6xl mb-0">A balanced question paper, in seconds</h1>
      <p className="text-indigo-200 text-lg">Set your marks and targets. Get a paper from your own question bank.</p>
      <ul className="space-y-4">{features.map(([Icon, title, text], i) => <li key={title} className="rise flex gap-4 items-center" style={{ animationDelay: `${0.15 * (i + 1)}s` }}>
        <span className="bg-white/10 text-sun rounded-xl p-3"><Icon size={20} /></span><span><b className="block">{title}</b><span className="text-indigo-200">{text}</span></span></li>)}</ul>
    </section>
    <section className="grid place-items-center p-5">
      <form onSubmit={handleSubmit(submit)} className="card rise w-full max-w-sm space-y-4 p-8 shadow-xl">
        <h2 className="text-3xl">{isNew ? "Create your account" : "Welcome back"}</h2>
        {isNew && <label className="block">Name<input className="input" required {...register("name")} /></label>}
        <label className="block">Email<input className="input" type="email" required {...register("email")} /></label>
        <label className="block">Password<span className="flex gap-2">
          <input className="input" type={show ? "text" : "password"} required minLength={8} {...register("password")} />
          <button type="button" aria-label={show ? "Hide password" : "Show password"} onClick={() => setShow(!show)}>{show ? <EyeOff /> : <Eye />}</button></span></label>
        <p role="alert" className="text-red-700">{error}</p>
        <button className="btn w-full">{isNew ? "Register" : "Log in"}</button>
        <button type="button" className="text-indigo-700 underline" onClick={() => { setNew(!isNew); setError(""); }}>{isNew ? "I already have an account" : "Create an account"}</button>
      </form>
    </section>
  </main>;
}
