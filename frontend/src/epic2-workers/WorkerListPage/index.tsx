import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { apiGet, apiPost } from "../../common/api";

interface Worker {
  id: string;
  full_name: string;
  phone: string | null;
  aadhaar_verified: number;
  skill_grade: string;
  status: string;
  uan: string | null;
  face_photo_url: string | null;
  created_at: string;
}

export default function WorkerListPage() {
  const [workers, setWorkers] = useState<Worker[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<"all" | "active" | "blacklisted">("all");

  useEffect(() => {
    fetchWorkers();
  }, [filter]);

  async function fetchWorkers() {
    setLoading(true);
    try {
      const params = filter !== "all" ? `?status=${filter}` : "";
      const data = await apiGet<Worker[]>(`/workers${params}`);
      setWorkers(data);
    } catch (err) {
      console.error("Failed to fetch workers:", err);
    } finally {
      setLoading(false);
    }
  }

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!search.trim()) {
      fetchWorkers();
      return;
    }
    setLoading(true);
    try {
      const data = await apiGet<Worker[]>(`/workers?search=${encodeURIComponent(search)}`);
      setWorkers(data);
    } catch (err) {
      console.error("Search failed:", err);
    } finally {
      setLoading(false);
    }
  }

  async function handleBlacklist(workerId: string) {
    const reason = prompt("Enter reason for blacklisting:");
    if (!reason) return;
    try {
      await apiPost("/workers/blacklist", { worker_id: workerId, employer_id: "", reason });
      alert("Worker blacklisted successfully");
      fetchWorkers();
    } catch (err) {
      console.error("Blacklist failed:", err);
    }
  }

  return (
    <div className="min-h-screen" style={{ background: "#f8f8fc" }}>
      {/* Header */}
      <header className="sticky top-0 z-50 px-4 py-3" style={{ background: "#1a1a2e", boxShadow: "0 2px 8px rgba(0,0,0,0.15)" }}>
        <div className="flex items-center justify-between max-w-7xl mx-auto">
          <div className="flex items-center gap-3">
            <Link to="/dashboard" className="text-white font-bold text-lg" style={{ fontFamily: "Inter, sans-serif" }}>
              Shram Sethu
            </Link>
            <span className="text-white opacity-50">|</span>
            <span className="text-white text-sm font-medium" style={{ fontFamily: "Inter, sans-serif" }}>Workers</span>
          </div>
          <div className="flex items-center gap-3">
            <Link
              to="/workers/add"
              className="px-4 py-2 rounded-lg text-sm font-semibold text-white transition-all"
              style={{ background: "#475569", fontFamily: "Inter, sans-serif" }}
            >
              + Add Worker
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto p-4 md:p-6">
        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4 mb-6">
          <div className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Total Workers</p>
            <p className="text-2xl font-bold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{workers.length}</p>
          </div>
          <div className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Active</p>
            <p className="text-2xl font-bold" style={{ color: "#00c853", fontFamily: "Inter, sans-serif" }}>
              {workers.filter(w => w.status === "active").length}
            </p>
          </div>
          <div className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Aadhaar Verified</p>
            <p className="text-2xl font-bold" style={{ color: "#475569", fontFamily: "Inter, sans-serif" }}>
              {workers.filter(w => w.aadhaar_verified === 1).length}
            </p>
          </div>
          <div className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Blacklisted</p>
            <p className="text-2xl font-bold" style={{ color: "#f44336", fontFamily: "Inter, sans-serif" }}>
              {workers.filter(w => w.status === "blacklisted").length}
            </p>
          </div>
        </div>

        {/* Search & Filter */}
        <div className="bg-white p-4 rounded-xl mb-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
          <form onSubmit={handleSearch} className="flex flex-col md:flex-row gap-3">
            <div className="flex-1 relative">
              <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-lg" style={{ color: "#8c8ca6" }}>search</span>
              <input
                type="text"
                placeholder="Search by name, phone, or UAN..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 rounded-lg border outline-none transition-all"
                style={{ 
                  borderColor: "#e0e0e8", 
                  color: "#1a1a2e", 
                  fontFamily: "Inter, sans-serif",
                  fontSize: "14px"
                }}
              />
            </div>
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value as any)}
              className="px-4 py-2.5 rounded-lg border outline-none transition-all"
              style={{ 
                borderColor: "#e0e0e8", 
                color: "#1a1a2e", 
                fontFamily: "Inter, sans-serif",
                fontSize: "14px",
                background: "white"
              }}
            >
              <option value="all">All Status</option>
              <option value="active">Active</option>
              <option value="blacklisted">Blacklisted</option>
            </select>
            <button
              type="submit"
              className="px-6 py-2.5 rounded-lg font-semibold text-white transition-all"
              style={{ background: "#475569", fontFamily: "Inter, sans-serif" }}
            >
              Search
            </button>
          </form>
        </div>

        {/* Worker List Table */}
        <div className="bg-white rounded-xl overflow-hidden" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
          {loading ? (
            <div className="p-8 text-center">
              <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Loading workers...</p>
            </div>
          ) : workers.length === 0 ? (
            <div className="p-8 text-center">
              <span className="material-symbols-outlined text-4xl mb-2" style={{ color: "#e0e0e8" }}>group</span>
              <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>No workers found</p>
              <Link to="/workers/add" className="inline-block mt-3 text-sm font-semibold" style={{ color: "#475569" }}>
                + Add your first worker
              </Link>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b" style={{ borderColor: "#e0e0e8", background: "#f8f8fc" }}>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Worker</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Contact</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Skill Grade</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Status</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>UAN</th>
                    <th className="text-right px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {workers.map((worker) => (
                    <tr key={worker.id} className="border-b hover:bg-gray-50" style={{ borderColor: "#e0e0e8" }}>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 rounded-full flex items-center justify-center text-white font-semibold" style={{ background: "#475569" }}>
                            {worker.full_name.charAt(0).toUpperCase()}
                          </div>
                          <span className="font-medium" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{worker.full_name}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <span style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif", fontSize: "14px" }}>
                          {worker.phone || "Not provided"}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <span className="px-2 py-1 rounded-full text-xs font-medium capitalize" 
                          style={{ 
                            background: worker.skill_grade === "skilled" ? "#e8f5e9" : "#fff3e0",
                            color: worker.skill_grade === "skilled" ? "#00c853" : "#ff9800",
                            fontFamily: "Inter, sans-serif"
                          }}>
                          {worker.skill_grade}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <span className="px-2 py-1 rounded-full text-xs font-medium capitalize" 
                          style={{ 
                            background: worker.status === "active" ? "#e8f5e9" : "#ffebee",
                            color: worker.status === "active" ? "#00c853" : "#f44336",
                            fontFamily: "Inter, sans-serif"
                          }}>
                          {worker.status}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <span style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif", fontSize: "14px" }}>
                          {worker.uan || "-"}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <Link
                            to={`/workers/${worker.id}`}
                            className="p-2 rounded-lg transition-all hover:bg-gray-100"
                            title="View Details"
                          >
                            <span className="material-symbols-outlined text-lg" style={{ color: "#475569" }}>visibility</span>
                          </Link>
                          <button
                            onClick={() => handleBlacklist(worker.id)}
                            className="p-2 rounded-lg transition-all hover:bg-gray-100"
                            title="Blacklist"
                            disabled={worker.status === "blacklisted"}
                          >
                            <span className="material-symbols-outlined text-lg" style={{ color: worker.status === "blacklisted" ? "#e0e0e8" : "#f44336" }}>block</span>
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}