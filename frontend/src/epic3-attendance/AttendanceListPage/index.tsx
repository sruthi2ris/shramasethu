import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { apiGet } from "../../common/api";

interface Shift {
  id: string;
  worker_id: string;
  site_id: string;
  contractor_id: string;
  scheduled_start: string | null;
  scheduled_end: string | null;
  break_minutes: number;
  checkin_at: string | null;
  checkout_at: string | null;
  checkin_method: string;
  hours_worked: number;
  overtime_hours: number;
  overtime_approved: boolean;
  actual_break_minutes: number | null;
  status: string;
  sync_status: string;
  notes: string | null;
  created_at: string;
}

export default function AttendanceListPage() {
  const [shifts, setShifts] = useState<Shift[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<"all" | "completed" | "in-progress">("all");
  const [dateFilter, setDateFilter] = useState(() => {
    const today = new Date();
    return today.toISOString().split("T")[0];
  });

  useEffect(() => {
    fetchShifts();
  }, [filter]);

  async function fetchShifts() {
    setLoading(true);
    try {
      const data = await apiGet<Shift[]>(`/attendance/sites/today?date=${dateFilter}`);
      setShifts(data);
    } catch (err) {
      console.error("Failed to fetch shifts:", err);
    } finally {
      setLoading(false);
    }
  }

  function formatTime(datetime: string | null) {
    if (!datetime) return "-";
    return new Date(datetime).toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
  }

  function formatDuration(hours: number) {
    const h = Math.floor(hours);
    const m = Math.round((hours - h) * 60);
    return `${h}h ${m}m`;
  }

  const filteredShifts = shifts.filter((shift) => {
    if (filter === "all") return true;
    if (filter === "completed") return shift.status === "completed";
    if (filter === "in-progress") return shift.status === "in_progress";
    return true;
  });

  const stats = {
    total: shifts.length,
    completed: shifts.filter((s) => s.status === "completed").length,
    inProgress: shifts.filter((s) => s.status === "in_progress").length,
    totalHours: shifts.reduce((acc, s) => acc + s.hours_worked, 0),
  };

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
            <span className="text-white text-sm font-medium" style={{ fontFamily: "Inter, sans-serif" }}>Attendance</span>
          </div>
          <div className="flex items-center gap-3">
            <Link
              to="/attendance/mark"
              className="px-4 py-2 rounded-lg text-sm font-semibold text-white transition-all"
              style={{ background: "#475569", fontFamily: "Inter, sans-serif" }}
            >
              + Mark Attendance
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto p-4 md:p-6">
        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4 mb-6">
          <div className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Total</p>
            <p className="text-2xl font-bold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{stats.total}</p>
          </div>
          <div className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Completed</p>
            <p className="text-2xl font-bold" style={{ color: "#00c853", fontFamily: "Inter, sans-serif" }}>{stats.completed}</p>
          </div>
          <div className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>In Progress</p>
            <p className="text-2xl font-bold" style={{ color: "#ff9800", fontFamily: "Inter, sans-serif" }}>{stats.inProgress}</p>
          </div>
          <div className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Total Hours</p>
            <p className="text-2xl font-bold" style={{ color: "#475569", fontFamily: "Inter, sans-serif" }}>{formatDuration(stats.totalHours)}</p>
          </div>
        </div>

        {/* Date Filter */}
        <div className="bg-white p-4 rounded-xl mb-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
          <div className="flex flex-col md:flex-row gap-3 items-start md:items-center justify-between">
            <div className="flex items-center gap-3">
              <input
                type="date"
                value={dateFilter}
                onChange={(e) => setDateFilter(e.target.value)}
                className="px-4 py-2 rounded-lg border outline-none"
                style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
              />
            </div>
            <div className="flex gap-2">
              {(["all", "in-progress", "completed"] as const).map((f) => (
                <button
                  key={f}
                  onClick={() => setFilter(f)}
                  className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
                  style={{
                    background: filter === f ? "#475569" : "#f8f8fc",
                    color: filter === f ? "#fff" : "#3d3d5c",
                    fontFamily: "Inter, sans-serif",
                  }}
                >
                  {f === "all" ? "All" : f === "in-progress" ? "In Progress" : "Completed"}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Attendance List */}
        <div className="bg-white rounded-xl overflow-hidden" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
          {loading ? (
            <div className="p-8 text-center">
              <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Loading...</p>
            </div>
          ) : filteredShifts.length === 0 ? (
            <div className="p-8 text-center">
              <span className="material-symbols-outlined text-4xl mb-2" style={{ color: "#e0e0e8" }}>fact_check</span>
              <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>No attendance records found</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b" style={{ borderColor: "#e0e0e8", background: "#f8f8fc" }}>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Worker</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Site</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Check In</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Check Out</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Hours</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Status</th>
                    <th className="text-right px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredShifts.map((shift) => (
                    <tr key={shift.id} className="border-b hover:bg-gray-50" style={{ borderColor: "#e0e0e8" }}>
                      <td className="px-4 py-3">
                        <span className="font-medium" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{shift.worker_id}</span>
                      </td>
                      <td className="px-4 py-3">
                        <span style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif", fontSize: "14px" }}>{shift.site_id}</span>
                      </td>
                      <td className="px-4 py-3">
                        <span style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif", fontSize: "14px" }}>{formatTime(shift.checkin_at)}</span>
                      </td>
                      <td className="px-4 py-3">
                        <span style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif", fontSize: "14px" }}>{formatTime(shift.checkout_at)}</span>
                      </td>
                      <td className="px-4 py-3">
                        <span style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif", fontSize: "14px" }}>{formatDuration(shift.hours_worked)}</span>
                        {shift.overtime_hours > 0 && (
                          <span className="ml-2 px-2 py-0.5 rounded-full text-xs" style={{ background: "#fff3e0", color: "#ff9800" }}>
                            +{formatDuration(shift.overtime_hours)} OT
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3">
                        <span className="px-2 py-1 rounded-full text-xs font-medium capitalize"
                          style={{
                            background: shift.status === "completed" ? "#e8f5e9" : shift.status === "in_progress" ? "#fff3e0" : "#f8f8fc",
                            color: shift.status === "completed" ? "#00c853" : shift.status === "in_progress" ? "#ff9800" : "#8c8ca6",
                            fontFamily: "Inter, sans-serif"
                          }}>
                          {shift.status.replace("_", " ")}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <Link
                          to={`/attendance/${shift.id}`}
                          className="p-2 rounded-lg transition-all hover:bg-gray-100 inline-block"
                        >
                          <span className="material-symbols-outlined text-lg" style={{ color: "#475569" }}>visibility</span>
                        </Link>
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