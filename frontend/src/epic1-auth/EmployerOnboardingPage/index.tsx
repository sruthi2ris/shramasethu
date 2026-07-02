import { useState } from "react";
import { useNavigate } from "react-router-dom";
import AuthLayout from "../../common/AuthLayout";
import AuthBrand from "../../common/AuthBrand";
import { apiPost } from "../../common/api";

const INDUSTRIES = [
  "Construction", "Manufacturing", "Logistics", "Agriculture",
  "Hospitality", "Retail", "Healthcare", "Education", "Other",
];

export default function EmployerOnboardingPage() {
  const navigate = useNavigate();
  const [legalName, setLegalName] = useState("");
  const [state, setState] = useState("");
  const [industry, setIndustry] = useState("");
  const [regNumber, setRegNumber] = useState("");
  const [tan, setTan] = useState("");
  const [pan, setPan] = useState("");
  const [gstin, setGstin] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    if (!legalName || !state || !industry) {
      setError("Please fill in all required fields");
      return;
    }
    setLoading(true);
    try {
      await apiPost("/auth/employer-profile", {
        legal_name: legalName,
        state,
        industry,
        registration_number: regNumber || undefined,
        tan: tan || undefined,
        pan: pan || undefined,
        gstin: gstin || undefined,
      });
      navigate("/dashboard");
    } catch (err: any) {
      setError(err.message || "Failed to save profile");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout>
      <AuthBrand showTagline={false} />

      <div className="text-center mb-8">
        <h2 className="text-white uppercase tracking-widest mb-1 font-bold" style={{ fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(20px, 2.8vw, 38px)" }}>
          Employer Profile
        </h2>
        <p className="text-sm md:text-base" style={{ color: "rgba(194,198,214,0.8)" }}>
          Tell us about your organisation
        </p>
      </div>

      <form onSubmit={handleSubmit} className="w-full space-y-4">
        <div className="space-y-2">
          <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
            <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>business</span>
            <input
              className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
              style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
              placeholder="Legal Name *"
              value={legalName}
              onChange={(e) => setLegalName(e.target.value)}
              required
            />
          </div>
        </div>

        <div className="space-y-2">
          <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
            <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>location_on</span>
            <input
              className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
              style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
              placeholder="State *"
              value={state}
              onChange={(e) => setState(e.target.value)}
              required
            />
          </div>
        </div>

        <div className="space-y-2">
          <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
            <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>category</span>
            <select
              className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
              style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
              value={industry}
              onChange={(e) => setIndustry(e.target.value)}
              required
            >
              <option value="" disabled>Select Industry *</option>
              {INDUSTRIES.map((ind) => (
                <option key={ind} value={ind}>{ind}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="space-y-2">
          <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
            <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>badge</span>
            <input
              className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
              style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
              placeholder="Registration Number (optional)"
              value={regNumber}
              onChange={(e) => setRegNumber(e.target.value)}
            />
          </div>
        </div>

        <div className="space-y-2">
          <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
            <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>receipt_long</span>
            <input
              className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
              style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
              placeholder="TAN (optional)"
              value={tan}
              onChange={(e) => setTan(e.target.value)}
            />
          </div>
        </div>

        <div className="space-y-2">
          <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
            <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>credit_card</span>
            <input
              className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
              style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
              placeholder="PAN (optional)"
              value={pan}
              onChange={(e) => setPan(e.target.value)}
            />
          </div>
        </div>

        <div className="space-y-2">
          <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
            <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>assignment</span>
            <input
              className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
              style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
              placeholder="GSTIN (optional)"
              value={gstin}
              onChange={(e) => setGstin(e.target.value)}
            />
          </div>
        </div>

        {error && <p className="text-[#ffb4ab] text-xs font-bold text-left" style={{ fontFamily: "'Work Sans', sans-serif" }}>{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="w-full py-4 sm:py-[18px] md:py-5 rounded-xl font-bold text-sm sm:text-base md:text-[17px] text-white uppercase tracking-widest transition-all cursor-pointer disabled:opacity-50"
          style={{ background: "linear-gradient(135deg, #4d8eff 0%, #005ac2 100%)", boxShadow: "inset 0 1px 0 rgba(255,255,255,0.2)", fontFamily: "'Work Sans', sans-serif" }}
        >
          {loading ? "Saving..." : "Complete Setup"}
        </button>
      </form>
    </AuthLayout>
  );
}
