import { useState, useEffect } from "react";
import { Link, useParams } from "react-router-dom";
import { apiGet, apiPost } from "../../common/api";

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
}

export default function AttendanceDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [shift, setShift] = useState<Shift | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [approving, setApproving] = useState(false);

  useEffect(() => {
    if (id) fetchShift(id);
  }, [id]);

  async function fetchShift(shiftId: string) {
    setLoading(true);
    try {
      const data = await apiGet<Shift>(`/attendance/shifts/${shiftId}`);
      setShift(data);
    } catch (err) {
      setError("Shift not found");
    } finally {
      setLoading(false);
    }
  }

  async function handleApproveOvertime(approved: boolean) {
    if (!shift) return;
    setApproving(true);
    try {
      const data = await apiPost<Shift>("/attendance/overtime/approve", { shift_id: shift.id, approved });
      setShift(data);
    } catch (err) {
      console.error("Failed to approve overtime:", err);
    } finally {
      setApproving(false);
    }
  }

  function formatDateTime(datetime: string | null) {
    if (!datetime) return "-";
    return new Date(datetime).toLocaleString("en-IN", {
      day: "numeric",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function formatDuration(hours: number) {
    const h = Math.floor(hours);
    const m = Math.round((hours - h) * 60);
    return `${h}h ${m}m`;
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: "#f8f8fc" }}>
        <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Loading...</p>
      </div>
    );
  }

  if (error || !shift) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center" style={{ background: "#f8f8fc" }}>
        <p style={{ color: "#f44336", fontFamily: "Inter, sans-serif" }}>{error || "Shift not found"}</p>
        <Link to="/attendance" className="mt-4" style={{ color: "#475569" }}>Back to Attendance</Link>
      </div>
    );
  }

  return (
    <div className="min-h-screen" style={{ background: "#f8f8fc" }}>
      {/* Header */}
      <header className="sticky top-0 z-50 px-4 py-3" style={{ background: "#1a1a2e", boxShadow: "0 2px 8px rgba(0,0,0,0.15)" }}>
        <div className="flex items-center justify-between max-w-2xl mx-auto">
          <div className="flex items-center gap-3">
            <Link to="/attendance" className="text-white">
              <span className="material-symbols-outlined">arrow_back</span>
            </Link>
            <span className="text-white font-semibold" style={{ fontFamily: "Inter, sans-serif" }}>Attendance Details</span>
          </div>
        </div>
      </header>

      <main className="max-w-2xl mx-auto p-4 md:p-6">
        {/* Status Card */}
        <div className="bg-white rounded-xl p-6 mb-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-xl font-bold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
              Shift Details
            </h1>
            <span className="px-3 py-1 rounded-full text-sm font-medium capitalize"
              style={{
                background: shift.status === "completed" ? "#e8f5e9" : shift.status === "in_progress" ? "#fff3e0" : "#f8f8fc",
                color: shift.status === "completed" ? "#00c853" : shift.status === "in_progress" ? "#ff9800" : "#8c8ca6",
                fontFamily: "Inter, sans-serif"
              }}>
              {shift.status.replace("_", " ")}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Worker ID</p>
              <p className="font-semibold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{shift.worker_id}</p>
            </div>
            <div>
              <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Site ID</p>
              <p className="font-semibold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{shift.site_id}</p>
            </div>
            <div>
              <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Contractor ID</p>
              <p className="font-semibold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{shift.contractor_id}</p>
            </div>
            <div>
              <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Check-in Method</p>
              <p className="font-semibold capitalize" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{shift.checkin_method.replace("_", " ")}</p>
            </div>
          </div>
        </div>

        {/* Time Details */}
        <div className="bg-white rounded-xl p-6 mb-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
          <h3 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
            Time Details
          </h3>
          
          <div className="space-y-4">
            <div className="flex justify-between items-center pb-3 border-b" style={{ borderColor: "#e0e0e8" }}>
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Scheduled</p>
                <p className="font-medium" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
                  {formatDateTime(shift.scheduled_start)} - {formatDateTime(shift.scheduled_end)}
                </p>
              </div>
            </div>

            <div className="flex justify-between items-center pb-3 border-b" style={{ borderColor: "#e0e0e8" }}>
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Actual Check In</p>
                <p className="font-medium" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{formatDateTime(shift.checkin_at)}</p>
              </div>
              <span className="material-symbols-outlined text-xl" style={{ color: "#00c853" }}>login</span>
            </div>

            <div className="flex justify-between items-center pb-3 border-b" style={{ borderColor: "#e0e0e8" }}>
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Actual Check Out</p>
                <p className="font-medium" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{formatDateTime(shift.checkout_at)}</p>
              </div>
              <span className="material-symbols-outlined text-xl" style={{ color: "#f44336" }}>logout</span>
            </div>

            <div className="flex justify-between items-center pb-3 border-b" style={{ borderColor: "#e0e0e8" }}>
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Break (Scheduled)</p>
                <p className="font-medium" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{shift.break_minutes} minutes</p>
              </div>
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Break (Actual)</p>
                <p className="font-medium" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{shift.actual_break_minutes || "-"} minutes</p>
              </div>
            </div>
          </div>
        </div>

        {/* Hours Summary */}
        <div className="bg-white rounded-xl p-6 mb-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
          <h3 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
            Hours Summary
          </h3>

          <div className="grid grid-cols-3 gap-4">
            <div className="text-center p-4 rounded-xl" style={{ background: "#f8f8fc" }}>
              <p className="text-2xl font-bold" style={{ color: "#475569", fontFamily: "Inter, sans-serif" }}>
                {formatDuration(shift.hours_worked)}
              </p>
              <p className="text-xs font-medium mt-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Total Hours</p>
            </div>
            <div className="text-center p-4 rounded-xl" style={{ background: "#fff3e0" }}>
              <p className="text-2xl font-bold" style={{ color: "#ff9800", fontFamily: "Inter, sans-serif" }}>
                {formatDuration(shift.overtime_hours)}
              </p>
              <p className="text-xs font-medium mt-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Overtime</p>
            </div>
            <div className="text-center p-4 rounded-xl" style={{ background: "#e8f5e9" }}>
              <p className="text-2xl font-bold" style={{ color: "#00c853", fontFamily: "Inter, sans-serif" }}>
                {formatDuration(shift.hours_worked - shift.overtime_hours)}
              </p>
              <p className="text-xs font-medium mt-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Regular Hours</p>
            </div>
          </div>

          {/* Overtime Approval (if overtime exists) */}
          {shift.overtime_hours > 0 && (
            <div className="mt-4 p-4 rounded-xl" style={{ background: "#fff3e0" }}>
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-semibold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>Overtime Approval</p>
                  <p className="text-sm" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>
                    {shift.overtime_approved ? "Approved" : "Pending approval"}
                  </p>
                </div>
                {!shift.overtime_approved && shift.status === "completed" && (
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleApproveOvertime(true)}
                      disabled={approving}
                      className="px-4 py-2 rounded-lg font-medium text-white transition-all"
                      style={{ background: "#00c853", fontFamily: "Inter, sans-serif" }}
                    >
                      Approve
                    </button>
                    <button
                      onClick={() => handleApproveOvertime(false)}
                      disabled={approving}
                      className="px-4 py-2 rounded-lg font-medium transition-all"
                      style={{ background: "#ffebee", color: "#f44336", fontFamily: "Inter, sans-serif" }}
                    >
                      Reject
                    </button>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Notes */}
        {shift.notes && (
          <div className="bg-white rounded-xl p-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <h3 className="text-lg font-semibold mb-2" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
              Notes
            </h3>
            <p style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>{shift.notes}</p>
          </div>
        )}
      </main>
    </div>
  );
}