import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiPost } from "../../common/api";

interface WorkerFormData {
  full_name: string;
  phone: string;
  contractor_id: string;
  site_id: string;
  skill_grade: string;
  agreed_rate: string;
  dob: string;
  gender: string;
  address: string;
  state: string;
  skill_certifications: string;
}

const initialForm: WorkerFormData = {
  full_name: "",
  phone: "",
  contractor_id: "",
  site_id: "",
  skill_grade: "unskilled",
  agreed_rate: "",
  dob: "",
  gender: "",
  address: "",
  state: "",
  skill_certifications: "",
};

export default function AddWorkerPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState<WorkerFormData>(initialForm);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function handleChange(e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) {
    const { name, value } = e.target;
    setForm(prev => ({ ...prev, [name]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await apiPost("/workers", {
        full_name: form.full_name,
        phone: form.phone || undefined,
        contractor_id: form.contractor_id,
        site_id: form.site_id,
        skill_grade: form.skill_grade,
        agreed_rate: form.agreed_rate ? parseFloat(form.agreed_rate) : undefined,
        dob: form.dob ? new Date(form.dob) : undefined,
        gender: form.gender || undefined,
        address: form.address || undefined,
        state: form.state || undefined,
        skill_certifications: form.skill_certifications || undefined,
      });
      navigate("/workers");
    } catch (err: any) {
      setError(err.message || "Failed to add worker");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen" style={{ background: "#f8f8fc" }}>
      {/* Header */}
      <header className="sticky top-0 z-50 px-4 py-3" style={{ background: "#1a1a2e", boxShadow: "0 2px 8px rgba(0,0,0,0.15)" }}>
        <div className="flex items-center justify-between max-w-3xl mx-auto">
          <div className="flex items-center gap-3">
            <Link to="/workers" className="text-white">
              <span className="material-symbols-outlined">arrow_back</span>
            </Link>
            <span className="text-white font-semibold" style={{ fontFamily: "Inter, sans-serif" }}>Add Worker</span>
          </div>
        </div>
      </header>

      {/* Form */}
      <main className="max-w-3xl mx-auto p-4 md:p-6">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Personal Information */}
          <div className="bg-white rounded-xl p-5" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <h3 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
              Personal Information
            </h3>
            
            <div className="grid gap-4">
              <div>
                <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                  Full Name <span style={{ color: "#f44336" }}>*</span>
                </label>
                <input
                  type="text"
                  name="full_name"
                  value={form.full_name}
                  onChange={handleChange}
                  required
                  className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                  style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  placeholder="Enter full name"
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Phone Number
                  </label>
                  <input
                    type="tel"
                    name="phone"
                    value={form.phone}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                    placeholder="+91XXXXXXXXXX"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Date of Birth
                  </label>
                  <input
                    type="date"
                    name="dob"
                    value={form.dob}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Gender
                  </label>
                  <select
                    name="gender"
                    value={form.gender}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif", background: "white" }}
                  >
                    <option value="">Select gender</option>
                    <option value="male">Male</option>
                    <option value="female">Female</option>
                    <option value="other">Other</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    State
                  </label>
                  <input
                    type="text"
                    name="state"
                    value={form.state}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                    placeholder="Enter state"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                  Address
                </label>
                <textarea
                  name="address"
                  value={form.address}
                  onChange={handleChange}
                  rows={2}
                  className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all resize-none"
                  style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  placeholder="Enter full address"
                />
              </div>
            </div>
          </div>

          {/* Work Information */}
          <div className="bg-white rounded-xl p-5" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
            <h3 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
              Work Information
            </h3>
            
            <div className="grid gap-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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
                    className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                    placeholder="Enter contractor ID"
                  />
                </div>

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
                    className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                    placeholder="Enter site ID"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Skill Grade
                  </label>
                  <select
                    name="skill_grade"
                    value={form.skill_grade}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif", background: "white" }}
                  >
                    <option value="unskilled">Unskilled</option>
                    <option value="semi-skilled">Semi-Skilled</option>
                    <option value="skilled">Skilled</option>
                    <option value="highly-skilled">Highly Skilled</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                    Agreed Rate (₹/day)
                  </label>
                  <input
                    type="number"
                    name="agreed_rate"
                    value={form.agreed_rate}
                    onChange={handleChange}
                    step="0.01"
                    className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                    style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                    placeholder="0.00"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-1.5" style={{ color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}>
                  Skill Certifications
                </label>
                <input
                  type="text"
                  name="skill_certifications"
                  value={form.skill_certifications}
                  onChange={handleChange}
                  className="w-full px-4 py-2.5 rounded-lg border outline-none transition-all"
                  style={{ borderColor: "#e0e0e8", color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}
                  placeholder="e.g., ITI, Diploma, Certification names"
                />
              </div>
            </div>
          </div>

          {/* Error Message */}
          {error && (
            <div className="p-4 rounded-lg" style={{ background: "#ffebee", color: "#f44336", fontFamily: "Inter, sans-serif" }}>
              {error}
            </div>
          )}

          {/* Submit Button */}
          <div className="flex gap-3">
            <Link
              to="/workers"
              className="flex-1 py-3 rounded-lg font-semibold text-center transition-all"
              style={{ background: "#e0e0e8", color: "#3d3d5c", fontFamily: "Inter, sans-serif" }}
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={loading}
              className="flex-1 py-3 rounded-lg font-semibold text-white transition-all disabled:opacity-50"
              style={{ background: "#475569", fontFamily: "Inter, sans-serif" }}
            >
              {loading ? "Adding Worker..." : "Add Worker"}
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}