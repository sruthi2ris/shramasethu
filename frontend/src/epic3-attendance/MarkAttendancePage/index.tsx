import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiPost } from "../../common/api";

interface CheckInForm {
  worker_id: string;
  site_id: string;
  contractor_id: string;
  scheduled_start: string;
  scheduled_end: string;
  break_minutes: number;
  checkin_method: string;
}

interface Shift {
  id: string;
  worker_id: string;
  checkin_at: string | null;
  break_minutes: number;
}

export default function MarkAttendancePage() {
  const navigate = useNavigate();
  const [step, setStep] = useState<"select" | "checkin" | "checkout">("select");
  const [form, setForm] = useState<CheckInForm>({
    worker_id: "",
    site_id: "",
    contractor_id: "",
    scheduled_start: "",
    scheduled_end: "",
    break_minutes: 30,
    checkin_method: "app_qr",
  });
  const [activeShift, setActiveShift] = useState<Shift | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  function handleChange(e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleCheckIn(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const data = await apiPost<Shift>("/attendance/checkin", {
        ...form,
        scheduled_start: form.scheduled_start ? new Date(form.scheduled_start).toISOString() : undefined,
        scheduled_end: form.scheduled_end ? new Date(form.scheduled_end).toISOString() : undefined,
      });
      setActiveShift(data);
      setSuccess("Check-in successful!");
      setStep("checkout");
    } catch (err: any) {
      setError(err.message || "Check-in failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleCheckOut() {
    if (!activeShift) return;
    setError("");
    setLoading(true);

    try {
      await apiPost("/attendance/checkout", { shift_id: activeShift.id });
      setSuccess("Check-out successful!");
      setTimeout(() => navigate("/attendance"), 1500);
    } catch (err: any) {
      setError(err.message || "Check-out failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleStartBreak() {
    if (!activeShift) return;
    setLoading(true);
    try {
      await apiPost("/attendance/break/start", { shift_id: activeShift.id });
      setSuccess("Break started");
    } catch (err: any) {
      setError(err.message || "Failed to start break");
    } finally {
      setLoading(false);
    }
  }

  async function handleEndBreak() {
    if (!activeShift) return;
    setLoading(true);
    try {
      await apiPost("/attendance/break/end", { shift_id: activeShift.id });
      setSuccess("Break ended");
    } catch (err: any) {
      setError(err.message || "Failed to end break");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen" style={{ background: "#f8f8fc" }}>
      {/* Header */}
      <header className="sticky top-0 z-50 px-4 py-3" style={{ background: "#1a1a2e", boxShadow: "0 2px 8px rgba(0,0,0,0.15)" }}>
        <div className="flex items-center justify-between max-w-lg mx-auto">
          <div className="flex items-center gap-3">
            <Link to="/attendance" className="text-white">
              <span className="material-symbols-outlined">arrow_back</span>
            </Link>
            <span className="text-white font-semibold" style={{ fontFamily: "Inter, sans-serif" }}>Mark Attendance</span>
          </div>
        </div>
      </header>

      <main className="max-w-lg mx-auto p-4 md:p-6">
        {success && (
          <div className="mb-4 p-4 rounded-lg flex items-center gap-2" style={{ background: "#e8f5e9", color: "#00c853" }}>
            <span className="material-symbols-outlined">check_circle</span>
            <span style={{ fontFamily: "Inter, sans-serif" }}>{success}</span>
          </div>
        )}

        {error && (
          <div className="mb-4 p-4 rounded-lg" style={{ background: "#ffebee", color: "#f44336", fontFamily: "Inter, sans-serif" }}>
            {error}
          </div>
        )}

        {step === "select" && (
          <div className="bg-white rounded-xl p-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <h2 className="text-xl font-bold mb-6 text-center" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
              Select Worker to Check In
            </h2>

            <form onSubmit={handleCheckIn} className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                  Worker ID <span style={{ color: "#f44336" }}>*</span>
                </label>
                <input
                  type="text"
                  name="worker_id"
                  value={form.worker_id}
                  onChange={handleChange}
                  required
                  className="w-full px-4 py-2.5 rounded-lg border outline-none"
                  style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  placeholder="Enter worker ID"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Site ID <span style={{ color: "#f44336" }}>*</span>
                  </label>
                  <input
                    type="text"
                    name="site_id"
                    value={form.site_id}
                    onChange={handleChange}
                    required
                    className="w-full px-4 py-2.5 rounded-lg border outline-none"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Contractor ID <span style={{ color: "#f44336" }}>*</span>
                  </label>
                  <input
                    type="text"
                    name="contractor_id"
                    value={form.contractor_id}
                    onChange={handleChange}
                    required
                    className="w-full px-4 py-2.5 rounded-lg border outline-none"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Scheduled Start
                  </label>
                  <input
                    type="datetime-local"
                    name="scheduled_start"
                    value={form.scheduled_start}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-lg border outline-none"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Scheduled End
                  </label>
                  <input
                    type="datetime-local"
                    name="scheduled_end"
                    value={form.scheduled_end}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-lg border outline-none"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                  Break Minutes
                </label>
                <select
                  name="break_minutes"
                  value={form.break_minutes}
                  onChange={handleChange}
                  className="w-full px-4 py-2.5 rounded-lg border outline-none"
                  style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif", background: "white" }}
                >
                  <option value={0}>No Break</option>
                  <option value={15}>15 minutes</option>
                  <option value={30}>30 minutes</option>
                  <option value={45}>45 minutes</option>
                  <option value={60}>60 minutes</option>
                </select>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-4 rounded-xl font-bold text-white text-lg transition-all disabled:opacity-50"
                style={{ background: "#475569", fontFamily: "Inter, sans-serif", marginTop: "1rem" }}
              >
                {loading ? "Checking In..." : "Check In"}
              </button>
            </form>
          </div>
        )}

        {step === "checkout" && activeShift && (
          <div className="space-y-4">
            {/* Active Shift Card */}
            <div className="bg-white rounded-xl p-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
                  Active Shift
                </h3>
                <span className="px-3 py-1 rounded-full text-sm font-medium" style={{ background: "#fff3e0", color: "#ff9800" }}>
                  In Progress
                </span>
              </div>

              <div className="space-y-3">
                <div className="flex justify-between">
                  <span style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Worker ID</span>
                  <span style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif", fontWeight: 500 }}>{activeShift.worker_id}</span>
                </div>
                <div className="flex justify-between">
                  <span style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Check In Time</span>
                  <span style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif", fontWeight: 500 }}>
                    {activeShift.checkin_at ? new Date(activeShift.checkin_at).toLocaleTimeString("en-IN") : "-"}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Break</span>
                  <span style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif", fontWeight: 500 }}>{activeShift.break_minutes} min</span>
                </div>
              </div>
            </div>

            {/* Break Actions */}
            <div className="bg-white rounded-xl p-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
              <h3 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
                Take Break
              </h3>
              <div className="flex gap-3">
                <button
                  onClick={handleStartBreak}
                  disabled={loading}
                  className="flex-1 py-3 rounded-lg font-semibold transition-all disabled:opacity-50"
                  style={{ background: "#fff3e0", color: "#ff9800", fontFamily: "Inter, sans-serif" }}
                >
                  Start Break
                </button>
                <button
                  onClick={handleEndBreak}
                  disabled={loading}
                  className="flex-1 py-3 rounded-lg font-semibold transition-all disabled:opacity-50"
                  style={{ background: "#e8f5e9", color: "#00c853", fontFamily: "Inter, sans-serif" }}
                >
                  End Break
                </button>
              </div>
            </div>

            {/* Checkout Button */}
            <button
              onClick={handleCheckOut}
              disabled={loading}
              className="w-full py-4 rounded-xl font-bold text-white text-lg transition-all disabled:opacity-50"
              style={{ background: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
            >
              {loading ? "Processing..." : "Check Out"}
            </button>
          </div>
        )}
      </main>
    </div>
  );
}