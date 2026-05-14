import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import Dashboard from "./pages/Dashboard";
import History from "./pages/History";
import ScanDetails from "./pages/ScanDetails";

export default function App() {
  return (
    <div className="app-shell">
      <Navbar />
      <main className="relative z-10 mx-auto max-w-7xl px-4 pb-20 pt-10 sm:px-6 lg:px-8 lg:pb-24 lg:pt-12">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/dashboard/:scanId" element={<Dashboard />} />
          <Route path="/scan/:scanId" element={<ScanDetails />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </main>
      <footer className="relative z-10 border-t border-white/[0.06] bg-surface-950/90 py-10 text-center backdrop-blur-md">
        <p className="mx-auto max-w-lg text-xs leading-relaxed text-slate-500">
          SecureDeploy performs static analysis only and does not execute code from scanned repositories. Only scan
          repositories you own or have permission to analyze.
        </p>
      </footer>
    </div>
  );
}
