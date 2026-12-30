import { createRoot } from "react-dom/client";
import { HashRouter, NavLink, Routes, Route, useLocation } from "react-router-dom";
import { LayoutDashboard, Library, FilePlus2, ChartColumn, GraduationCap, LogOut } from "lucide-react";
import Dashboard from "./pages/Dashboard";
import Questions from "./pages/Questions";
import Generate from "./pages/Generate";
import Compare from "./pages/Compare";
import Login from "./pages/Login";
import { SavedPaper } from "./pages/PaperSheet";
import "@fontsource-variable/playfair-display";
import "@fontsource-variable/plus-jakarta-sans";
import "@fontsource-variable/newsreader";
import "./index.css";
const links = [["/", "Dashboard", LayoutDashboard, Dashboard], ["/questions", "Question bank", Library, Questions],
  ["/generate", "Generate", FilePlus2, Generate], ["/compare", "Compare", ChartColumn, Compare]];
const item = "flex gap-3 items-center whitespace-nowrap rounded-xl px-3 py-2.5 transition";
function App() {
  const { pathname } = useLocation();
  return <div className="md:flex min-h-screen">
    <nav className="night flex md:flex-col gap-1 p-3 md:p-4 md:w-64 shrink-0 overflow-x-auto md:sticky md:top-0 md:h-screen">
      <div className="hidden md:flex items-center gap-3 mb-8 mt-2"><span className="bg-sun text-indigo-950 rounded-xl p-2"><GraduationCap /></span>
        <span className="font-display font-semibold text-xl leading-tight">Question Paper<br />Generator</span></div>
      {links.map(([to, label, Icon]) => <NavLink key={to} to={to} end className={({ isActive }) => `${item} ${isActive ? "bg-white/15 text-sun font-semibold" : "hover:bg-white/10"}`}><Icon size={18} />{label}</NavLink>)}
      <button className={`${item} md:mt-auto hover:bg-white/10 cursor-pointer`} onClick={() => { sessionStorage.clear(); location.reload(); }}><LogOut size={18} />Log out</button>
    </nav>
    <main key={pathname} className="rise flex-1 min-w-0 p-5 md:p-10 max-w-6xl">
      <Routes>{links.map(([to, , , Page]) => <Route key={to} path={to} element={<Page />} />)}<Route path="/paper/:id" element={<SavedPaper />} /></Routes>
    </main>
  </div>;
}
createRoot(document.getElementById("root")).render(!sessionStorage.token ? <Login /> : <HashRouter><App /></HashRouter>);
