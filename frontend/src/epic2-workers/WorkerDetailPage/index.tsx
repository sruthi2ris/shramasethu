import { useState, useEffect } from "react";
import { Link, useParams } from "react-router-dom";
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

export default function WorkerDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [worker, setWorker] = useState<Worker | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [upgrading, setUpgrading] = useState(false);

  useEffect(() => {
    if (id) fetchWorker(id);
  }, [id]);

  async function fetchWorker(workerId: string) {
    setLoading(true);
    try {
      const data = await apiGet<Worker>(`/workers/${workerId}`);
      setWorker(data);
    } catch (err) {
      setError("Worker not found");
    } finally {
      setLoading(false);
    }
  }

  async function handleSkillUpgrade(newGrade: string) {
    if (!worker) return;
    setUpgrading(true);
    try {
      const result = await apiPost<{ grade: string }>("/workers/upgrade-skill", { worker_id: worker.id, new_grade: newGrade });
      alert(`Skill upgraded to ${result.grade}`);
      fetchWorker(worker.id);
    } catch (err) {
      alert("Error upgrading skill");
    } finally {
      setUpgrading(false);
    }
  }

  async function handleBlacklist() {
    if (!worker) return;
    const reason = prompt("Enter reason for blacklisting:");
    if (!reason) return;
    try {
      await apiPost("/workers/blacklist", { worker_id: worker.id, employer_id: "", reason });
      alert("Worker blacklisted");
      fetchWorker(worker.id);
    } catch (err) {
      alert("Error blacklisting worker");
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: "#f8f8fc" }}>
        <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Loading...</p>
      </div>
    );
  }

  if (error || !worker) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center" style={{ background: "#f8f8fc" }}>
        <p style={{ color: "#f44336", fontFamily: "Inter, sans-serif" }}>{error || "Worker not found"}</p>
        <Link to="/workers" className="mt-4" style={{ color: "#475569" }}>Back to Workers</Link>
      </div>
    );
  }

  return (
    <div className="min-h-screen" style={{ background: "#f8f8fc" }}>
      {/* Header */}
      <header className="sticky top-0 z-50 px-4 py-3" style={{ background: "#1a1a2e", boxShadow: "0 2px 8px rgba(0,0,0,0.15)" }}>
        <div className="flex items-center justify-between max-w-4xl mx-auto">
          <div className="flex items-center gap-3">
            <Link to="/workers" className="text-white">
              <span className="material-symbols-outlined">arrow_back</span>
            </Link>
            <span className="text-white font-semibold" style={{ fontFamily: "Inter, sans-serif" }}>Worker Details</span>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={handleBlacklist}
              disabled={worker.status === "blacklisted"}
              className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
              style={{ 
                background: worker.status === "blacklisted" ? "#e0e0e8" : "#ffebee", 
                color: worker.status === "blacklisted" ? "#8c8ca6" : "#f44336",
                fontFamily: "Inter, sans-serif"
              }}
            >
              {worker.status === "blacklisted" ? "Blacklisted" : "Blacklist"}
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto p-4 md:p-6">
        {/* Profile Card */}
        <div className="bg-white rounded-xl p-6 mb-6" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
          <div className="flex items-start gap-5">
            <div className="w-20 h-20 rounded-full flex items-center justify-center text-white text-2xl font-bold" style={{ background: "#475569" }}>
              {worker.full_name.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1">
              <h1 className="text-xl font-bold mb-1" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
                {worker.full_name}
              </h1>
              <div className="flex flex-wrap items-center gap-3 mb-3">
                <span className="px-2 py-1 rounded-full text-xs font-medium capitalize" 
                  style={{ 
                    background: worker.status === "active" ? "#e8f5e9" : "#ffebee",
                    color: worker.status === "active" ? "#00c853" : "#f44336",
                    fontFamily: "Inter, sans-serif"
                  }}>
                  {worker.status}
                </span>
                <span className="px-2 py-1 rounded-full text-xs font-medium capitalize" 
                  style={{ 
                    background: worker.aadhaar_verified ? "#e3f2fd" : "#fff3e0",
                    color: worker.aadhaar_verified ? "#2196f3" : "#ff9800",
                    fontFamily: "Inter, sans-serif"
                  }}>
                  {worker.aadhaar_verified ? "Aadhaar Verified" : "Aadhaar Not Verified"}
                </span>
              </div>
              <p className="text-sm" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>
                Worker ID: <span className="font-mono">{worker.id}</span>
              </p>
            </div>
          </div>
        </div>

        {/* Details Grid */}
        <div className="grid md:grid-cols-2 gap-6">
          {/* Contact Information */}
          <div className="bg-white rounded-xl p-5" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <h3 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
              Contact Information
            </h3>
            <div className="space-y-3">
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Phone</p>
                <p style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{worker.phone || "Not provided"}</p>
              </div>
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>UAN (Universal Account Number)</p>
                <p style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>{worker.uan || "Not assigned"}</p>
              </div>
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Joined Date</p>
                <p style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
                  {new Date(worker.created_at).toLocaleDateString("en-IN", { 
                    day: "numeric", 
                    month: "long", 
                    year: "numeric" 
                  })}
                </p>
              </div>
            </div>
          </div>

          {/* Work Information */}
          <div className="bg-white rounded-xl p-5" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <h3 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
              Work Information
            </h3>
            <div className="space-y-3">
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Skill Grade</p>
                <div className="flex items-center gap-2">
                  <p style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }} className="capitalize">{worker.skill_grade}</p>
                  <select
                    onChange={(e) => handleSkillUpgrade(e.target.value)}
                    disabled={upgrading}
                    className="text-xs px-2 py-1 rounded border"
                    style={{ borderColor: "#e0e0e8", fontFamily: "Inter, sans-serif" }}
                  >
                    <option value="">Upgrade</option>
                    <option value="unskilled">Unskilled</option>
                    <option value="semi-skilled">Semi-Skilled</option>
                    <option value="skilled">Skilled</option>
                    <option value="highly-skilled">Highly Skilled</option>
                  </select>
                </div>
              </div>
              <div>
                <p className="text-xs font-medium mb-0.5" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Face Photo</p>
                {worker.face_photo_url ? (
                  <img src={worker.face_photo_url} alt="Worker" className="w-20 h-20 rounded-lg object-cover" />
                ) : (
                  <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Not uploaded</p>
                )}
              </div>
            </div>
          </div>

          {/* Documents */}
          <div className="bg-white rounded-xl p-5 md:col-span-2" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <h3 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
              Documents
            </h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="border rounded-lg p-4 text-center" style={{ borderColor: "#e0e0e8" }}>
                <span className="material-symbols-outlined text-3xl mb-2" style={{ color: "#8c8ca6" }}>badge</span>
                <p className="text-sm font-medium" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>Aadhaar Card</p>
                <p className="text-xs" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>
                  {worker.aadhaar_verified ? "Verified" : "Not uploaded"}
                </p>
              </div>
              <div className="border rounded-lg p-4 text-center" style={{ borderColor: "#e0e0e8" }}>
                <span className="material-symbols-outlined text-3xl mb-2" style={{ color: "#8c8ca6" }}>description</span>
                <p className="text-sm font-medium" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>UAN Card</p>
                <p className="text-xs" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>
                  {worker.uan ? "Generated" : "Pending"}
                </p>
              </div>
              <div className="border rounded-lg p-4 text-center" style={{ borderColor: "#e0e0e8" }}>
                <span className="material-symbols-outlined text-3xl mb-2" style={{ color: "#8c8ca6" }}>work</span>
                <p className="text-sm font-medium" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>PF Card</p>
                <p className="text-xs" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Pending</p>
              </div>
              <div className="border rounded-lg p-4 text-center" style={{ borderColor: "#e0e0e8" }}>
                <span className="material-symbols-outlined text-3xl mb-2" style={{ color: "#8c8ca6" }}>health_and_safety</span>
                <p className="text-sm font-medium" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>ESIC Card</p>
                <p className="text-xs" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Pending</p>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}