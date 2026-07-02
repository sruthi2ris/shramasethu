import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AuthLayout from "../../common/AuthLayout";
import AuthBrand from "../../common/AuthBrand";
import { apiPost } from "../../common/api";

export default function LoginPage() {
  const navigate = useNavigate();
  const [credential, setCredential] = useState("");
  const [password, setPassword] = useState("");
  const [showPwd, setShowPwd] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    const endpoint = credential.includes("@") ? "login-email" : "login-username";
    const body = credential.includes("@")
      ? { email: credential, password }
      : { username: credential, password };

    try {
      const data = await apiPost<{ access_token: string; refresh_token: string }>(`/auth/${endpoint}`, body);
      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("refresh_token", data.refresh_token);
      navigate("/dashboard");
    } catch (err: any) {
      setError(err.message || "Invalid email or password");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout>
      <AuthBrand />

      <div className="text-center mb-4">
        <h2 className="text-white uppercase tracking-widest mb-0.5 font-bold" style={{ fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(18px, 2.5vw, 32px)" }}>
          Login
        </h2>
        <p className="text-xs md:text-sm" style={{ color: "rgba(194,198,214,0.8)" }}>
          Enter your credentials to continue
        </p>
      </div>

      <form className="w-full space-y-2" onSubmit={handleSubmit}>
        <div className="bg-white flex items-center px-3 py-2 sm:px-4 sm:py-2.5 md:px-5 md:py-3 rounded-xl cursor-pointer transition-all hover:brightness-110">
          <span className="material-symbols-outlined mr-2 text-lg sm:text-xl" style={{ color: "rgba(36,58,85,0.7)" }}>person</span>
          <input
            className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
            style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(13px, 1vw, 16px)" }}
            placeholder="Email / Username"
            type="text"
            value={credential}
            onChange={(e) => setCredential(e.target.value)}
          />
        </div>

        <div className="bg-white flex items-center px-3 py-2 sm:px-4 sm:py-2.5 md:px-5 md:py-3 rounded-xl cursor-pointer transition-all hover:brightness-110 relative">
          <span className="material-symbols-outlined mr-2 text-lg sm:text-xl" style={{ color: "rgba(36,58,85,0.7)" }}>lock</span>
          <input
            className="bg-transparent border-none p-0 focus:ring-0 w-full outline-none"
            style={{ color: "#0a1628", fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(13px, 1vw, 16px)", paddingRight: 32 }}
            placeholder="Password"
            type={showPwd ? "text" : "password"}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <button
            type="button"
            className="bg-transparent border-none cursor-pointer p-0 transition-colors absolute right-2 sm:right-3 md:right-4"
            style={{ color: "rgba(36,58,85,0.7)" }}
            onClick={() => setShowPwd(!showPwd)}
          >
            <span className="material-symbols-outlined text-lg">{showPwd ? "visibility_off" : "visibility"}</span>
          </button>
        </div>
        {error && (
          <p className="text-[#ffb4ab] text-xs font-bold ml-1" style={{ fontFamily: "'Work Sans', sans-serif" }}>
            {error}
          </p>
        )}

        <div className="flex items-center justify-between py-1">
          <label className="flex items-center group cursor-pointer">
            <input type="checkbox" defaultChecked className="h-4 w-4 rounded" style={{ accentColor: "#adc6ff" }} />
            <span className="ml-1.5 text-xs text-white font-bold" style={{ fontFamily: "'Work Sans', sans-serif" }}>
              Remember me
            </span>
          </label>
          <Link
            to="/forgot-password"
            className="text-xs font-bold transition-colors"
            style={{ color: "#adc6ff", fontFamily: "'Work Sans', sans-serif", textDecoration: "none" }}
          >
            Forgot Password?
          </Link>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-2.5 sm:py-3 md:py-3.5 rounded-xl font-bold text-xs sm:text-sm md:text-[15px] text-white uppercase tracking-widest transition-all cursor-pointer disabled:opacity-50"
          style={{
            background: "linear-gradient(135deg, #4d8eff 0%, #005ac2 100%)",
            boxShadow: "inset 0 1px 0 rgba(255,255,255,0.2)",
            fontFamily: "'Work Sans', sans-serif",
          }}
        >
          {loading ? "Signing in..." : "Login"}
        </button>
      </form>

      <div className="w-full flex items-center my-2">
        <div className="flex-1 h-px" style={{ background: "linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.2) 50%, transparent 100%)" }} />
        <span className="px-3 text-[10px]" style={{ color: "rgba(194,198,214,0.5)" }}>OR</span>
        <div className="flex-1 h-px" style={{ background: "linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.2) 50%, transparent 100%)" }} />
      </div>

      <div className="mb-2 text-center">
        <p className="text-xs" style={{ color: "rgba(194,198,214,0.8)" }}>
          Don't have an account?
          <Link to="/register" className="font-bold ml-1 transition-colors" style={{ color: "#adc6ff", fontFamily: "'Work Sans', sans-serif", textDecoration: "none" }}>
            Sign Up
          </Link>
        </p>
      </div>

      <div className="flex items-center gap-1.5" style={{ color: "rgba(194,198,214,0.6)" }}>
        <span className="material-symbols-outlined text-[14px]">verified_user</span>
        <span className="text-[10px] tracking-wider uppercase" style={{ fontFamily: "'Work Sans', sans-serif" }}>Secure Access</span>
      </div>
    </AuthLayout>
  );
}
