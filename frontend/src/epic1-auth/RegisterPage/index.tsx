import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AuthLayout from "../../common/AuthLayout";
import AuthBrand from "../../common/AuthBrand";
import { apiPost } from "../../common/api";

export default function RegisterPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [email, setEmail] = useState("");
  const [regId, setRegId] = useState("");
  const [otp, setOtp] = useState(["", "", "", "", "", ""]);
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleEmailSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await apiPost<{ registration_id: string }>("/auth/register-email", { email });
      setRegId(data.registration_id);
      setStep(2);
    } catch (err: any) {
      setError(err.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleOtpSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await apiPost("/auth/verify-otp", { registration_id: regId, otp: otp.join("") });
      setStep(3);
    } catch (err: any) {
      setError(err.message || "Invalid OTP");
    } finally {
      setLoading(false);
    }
  }

  async function handlePasswordSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    if (password !== confirm) {
      setError("Passwords do not match");
      return;
    }
    setLoading(true);
    try {
      await apiPost("/auth/set-password", { registration_id: regId, password });
      navigate("/login");
    } catch (err: any) {
      setError(err.message || "Failed to set password");
    } finally {
      setLoading(false);
    }
  }

  function handleOtpChange(index: number, value: string) {
    if (value && !/^\d$/.test(value)) return;
    const next = [...otp];
    next[index] = value;
    setOtp(next);
    if (value && index < 5) {
      document.getElementById(`reg-otp-${index + 1}`)?.focus();
    }
  }

  function handleOtpKeyDown(index: number, e: React.KeyboardEvent) {
    if (e.key === "Backspace" && !otp[index] && index > 0) {
      document.getElementById(`reg-otp-${index - 1}`)?.focus();
    }
  }

  const titles = ["Create your account", "Check your email", "Set your password"];
  const subtitles = [
    "Start managing your workforce",
    `We sent a 6-digit code to ${email}`,
    "Choose a strong password",
  ];

  return (
    <AuthLayout>
      <AuthBrand showTagline={false} />

      <div className="text-center mb-8">
        <h2 className="text-white uppercase tracking-widest mb-1 font-bold" style={{ fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(20px, 2.8vw, 38px)" }}>
          {titles[step - 1]}
        </h2>
        <p className="text-sm md:text-base" style={{ color: "rgba(194,198,214,0.8)" }}>
          {subtitles[step - 1]}
        </p>
      </div>

      {step === 1 && (
        <form onSubmit={handleEmailSubmit} className="w-full space-y-5" noValidate>
          <div className="space-y-2">
            <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
              <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>person</span>
              <input
                className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
                style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
                placeholder="Work email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                autoComplete="email"
                autoFocus
                required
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
            {loading ? "Sending..." : "Continue"}
          </button>
        </form>
      )}

      {step === 2 && (
        <form onSubmit={handleOtpSubmit} className="w-full space-y-5">
          <div className="space-y-2">
            <div className="flex gap-1.5 justify-center mb-3">
              {otp.map((digit, i) => (
                <input
                  key={i}
                  id={`reg-otp-${i}`}
                  type="text"
                  value={digit}
                  onChange={(e) => handleOtpChange(i, e.target.value)}
                  onKeyDown={(e) => handleOtpKeyDown(i, e)}
                  autoFocus={i === 0}
                  maxLength={1}
                  style={{
                    width: "clamp(48px, 6vw, 72px)", height: "clamp(52px, 7vw, 72px)", textAlign: "center", fontSize: "clamp(18px, 2.5vw, 28px)", fontWeight: 600,
                    padding: "8px 0", background: "white", border: "1px solid rgba(0,0,0,0.1)",
                    borderRadius: "clamp(10px, 1.5vw, 16px)", color: "#0a1628", outline: "none", fontFamily: "'Work Sans', sans-serif",
                  }}
                />
              ))}
            </div>
          </div>
          {error && <p className="text-[#ffb4ab] text-xs font-bold text-left" style={{ fontFamily: "'Work Sans', sans-serif" }}>{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="w-full py-4 sm:py-[18px] md:py-5 rounded-xl font-bold text-sm sm:text-base md:text-[17px] text-white uppercase tracking-widest transition-all cursor-pointer disabled:opacity-50"
            style={{ background: "linear-gradient(135deg, #4d8eff 0%, #005ac2 100%)", boxShadow: "inset 0 1px 0 rgba(255,255,255,0.2)", fontFamily: "'Work Sans', sans-serif" }}
          >
            {loading ? "Verifying..." : "Verify"}
          </button>
        </form>
      )}

      {step === 3 && (
        <form onSubmit={handlePasswordSubmit} className="w-full space-y-5">
          <div className="space-y-2">
            <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
              <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>lock</span>
              <input
                className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
                style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
                placeholder="Password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="new-password"
                required
              />
            </div>
          </div>
          <div className="space-y-2">
            <div className="bg-white flex items-center px-4 py-3 sm:px-5 sm:py-4 md:px-6 md:py-[18px] rounded-xl cursor-pointer transition-all hover:brightness-110">
              <span className="material-symbols-outlined mr-3" style={{ color: "rgba(36,58,85,0.7)" }}>key</span>
              <input
                className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
                style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(14px, 1.2vw, 18px)" }}
                placeholder="Confirm Password"
                type="password"
                value={confirm}
                onChange={(e) => setConfirm(e.target.value)}
                autoComplete="new-password"
                required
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
            {loading ? "Creating..." : "Create Account"}
          </button>
        </form>
      )}

      <div className="text-center mt-8">
        <p className="text-sm" style={{ color: "rgba(194,198,214,0.5)" }}>
          {step === 1 ? (
            <>Already have an account? <Link to="/login" className="font-bold ml-1" style={{ color: "#adc6ff", fontFamily: "'Work Sans', sans-serif", textDecoration: "none" }}>Sign in</Link></>
          ) : (
            <button
              type="button"
              onClick={() => setStep(step - 1)}
              className="bg-transparent border-none cursor-pointer font-bold"
              style={{ color: "#adc6ff", fontFamily: "'Work Sans', sans-serif" }}
            >
              Back to {step === 2 ? "email" : "OTP"}
            </button>
          )}
        </p>
      </div>
    </AuthLayout>
  );
}
