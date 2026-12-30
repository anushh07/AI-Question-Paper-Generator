import axios from "axios";
import { useCallback, useEffect, useState } from "react";
export const api = axios.create({ baseURL: "/api" });
api.interceptors.request.use(c => { if (sessionStorage.token) c.headers.Authorization = `Bearer ${sessionStorage.token}`; return c; });
api.interceptors.response.use(r => r, e => {
  if (e.response?.status === 401 && sessionStorage.token) { sessionStorage.clear(); location.reload(); }
  return Promise.reject(e);
});
export const downloadPdf = id => api.get(`/papers/${id}/pdf`, { responseType: "blob" }).then(r => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(r.data); a.download = `paper-${id}.pdf`; a.click(); URL.revokeObjectURL(a.href);
}).catch(e => alert(message(e)));
export const message = e => {
  const d = e.response?.data?.detail;
  return Array.isArray(d) ? d.map(x => x.msg || x).join(". ") : d || "Cannot reach the server. Check that the backend is running.";
};
export function useData(url) {
  const [data, setData] = useState(), [error, setError] = useState("");
  const load = useCallback(() => api.get(url).then(r => setData(r.data)).catch(e => setError(message(e))), [url]);
  useEffect(() => { load(); }, [load]);
  return { data, error, load };
}
export const Status = ({ error }) => <p role="status" className={error ? "text-red-700" : "text-slate-500"}>{error || "Loading…"}</p>;
