// import { useState, useEffect } from "react";
// import { Link } from "react-router-dom";
// import { apiGet } from "../common/api";

// interface DashboardData {
//   totalWorkers: number;
//   activeToday: number;
//   pendingAttendance: number;
//   monthlyPayroll: number;
// }

// export default function DashboardPage() {
//   const [data, setData] = useState<DashboardData | null>(null);
//   const [loading, setLoading] = useState(true);

//   useEffect(() => {
//     async function fetchDashboard() {
//       try {
//         const today = new Date().toISOString().split("T")[0];
//         const [workers, shifts, payroll] = await Promise.all([
//           apiGet<any[]>("/workers"),
//           apiGet<any[]>(`/attendance/sites/today?date=${today}`),
//           apiGet<any>("/payroll/summary").catch(() => null),
//         ]);
//         const active = workers.filter((w: any) => w.status === "active").length;
//         const pending = shifts.filter((s: any) => s.status === "in_progress").length;
//         setData({
//           totalWorkers: workers.length,
//           activeToday: active,
//           pendingAttendance: pending,
//           monthlyPayroll: payroll?.total_amount ?? 0,
//         });
//       } catch {
//         setData(null);
//       } finally {
//         setLoading(false);
//       }
//     }
//     fetchDashboard();
//   }, []);

//   const stats = data ? [
//     { label: "Total Workers", value: String(data.totalWorkers), icon: "group", color: "#475569" },
//     { label: "Active Today", value: String(data.activeToday), icon: "check_circle", color: "#00c853" },
//     { label: "Pending Attendance", value: String(data.pendingAttendance), icon: "schedule", color: "#ff9800" },
//     { label: "This Month Payroll", value: `₹${(data.monthlyPayroll / 100000).toFixed(1)}L`, icon: "payments", color: "#475569" },
//   ] : [];

//   const menuItems = [
//     { label: "Workers", icon: "group", path: "/workers", desc: "Manage worker profiles" },
//     { label: "Attendance", icon: "fact_check", path: "/attendance", desc: "Track daily attendance" },
//     { label: "Payroll", icon: "payments", path: "/payroll", desc: "Process monthly wages" },
//     { label: "Reports", icon: "assessment", path: "/reports", desc: "Analytics & insights" },
//   ];

//   return (
//     <div className="min-h-screen" style={{ background: "#f8f8fc" }}>
//       {/* Header */}
//       <header className="sticky top-0 z-50 px-4 py-3" style={{ background: "#1a1a2e", boxShadow: "0 2px 8px rgba(0,0,0,0.15)" }}>
//         <div className="flex items-center justify-between max-w-7xl mx-auto">
//           <div className="flex items-center gap-3">
//             <span className="text-white font-bold text-lg" style={{ fontFamily: "Inter, sans-serif" }}>
//               Shram Sethu
//             </span>
//           </div>
//           <div className="flex items-center gap-4">
//             <button className="text-white">
//               <span className="material-symbols-outlined">notifications</span>
//             </button>
//             <div className="w-8 h-8 rounded-full bg-slate-600 flex items-center justify-center text-white text-sm font-semibold">
//               A
//             </div>
//           </div>
//         </div>
//       </header>

//       {/* Main Content */}
//       <main className="max-w-7xl mx-auto p-4 md:p-6">
//         {/* Welcome */}
//         <div className="mb-6">
//           <h1 className="text-2xl font-bold mb-1" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
//             Welcome back
//           </h1>
//           <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>
//             Here's what's happening with your workforce today.
//           </p>
//         </div>

//         {/* Stats Grid */}
//         {loading ? (
//           <div className="flex justify-center py-12">
//             <p style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>Loading dashboard...</p>
//           </div>
//         ) : (
//         <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4 mb-8">
//           {stats.map((stat, i) => (
//             <div key={i} className="bg-white p-4 rounded-xl" style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}>
//               <div className="flex items-center justify-between mb-2">
//                 <span className="material-symbols-outlined text-xl" style={{ color: stat.color }}>
//                   {stat.icon}
//                 </span>
//               </div>
//               <p className="text-xs font-medium mb-1" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>
//                 {stat.label}
//               </p>
//               <p className="text-xl font-bold" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
//                 {stat.value}
//               </p>
//             </div>
//           ))}
//         </div>
//         )}

//         {/* Quick Actions */}
//         <h2 className="text-lg font-semibold mb-4" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
//           Quick Actions
//         </h2>
//         <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
//           {menuItems.map((item, i) => (
//             <Link
//               key={i}
//               to={item.path}
//               className="bg-white p-5 rounded-xl transition-all hover:shadow-md"
//               style={{ boxShadow: "0 1px 3px rgba(0,0,0,0.08)" }}
//             >
//               <span className="material-symbols-outlined text-2xl mb-3 block" style={{ color: "#475569" }}>
//                 {item.icon}
//               </span>
//               <p className="font-semibold mb-1" style={{ color: "#1a1a2e", fontFamily: "Inter, sans-serif" }}>
//                 {item.label}
//               </p>
//               <p className="text-xs" style={{ color: "#8c8ca6", fontFamily: "Inter, sans-serif" }}>
//                 {item.desc}
//               </p>
//             </Link>
//           ))}
//         </div>
//       </main>
//     </div>
//   );
// }
import { useState, useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { apiGet } from "../common/api";

interface DashboardData {
  totalWorkers: number;
  activeToday: number;
  pendingAttendance: number;
  monthlyPayroll: number;
}

/* ---------- design tokens ----------
   ink        #14142B   primary text / header
   ink-soft   #45455C   secondary text
   muted      #8C8CA6   tertiary text
   bg         #F5F5FB   page background
   surface    #FFFFFF   cards
   border     rgba(20,20,43,.07)
   accent     #F2703A   safety-orange (signature)
   accent-soft#FEF1EA
   success    #1F9D63
   success-soft #E7F8EF
   warning    #F5A623
   warning-soft #FEF6E7
   info       #475569
   info-soft  #EEF1F5
------------------------------------ */

function useCountUp(target: number, duration = 900, active = true) {
  const [value, setValue] = useState(0);
  const raf = useRef<number | null>(null);

  useEffect(() => {
    if (!active) return;
    const start = performance.now();
    const from = 0;
    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (prefersReduced) {
      setValue(target);
      return;
    }
    function tick(now: number) {
      const p = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      setValue(Math.round(from + (target - from) * eased));
      if (p < 1) raf.current = requestAnimationFrame(tick);
    }
    raf.current = requestAnimationFrame(tick);
    return () => {
      if (raf.current) cancelAnimationFrame(raf.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [target, active]);

  return value;
}

function getGreeting() {
  const h = new Date().getHours();
  if (h < 12) return "Good morning";
  if (h < 17) return "Good afternoon";
  return "Good evening";
}

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    async function fetchDashboard() {
      try {
        const today = new Date().toISOString().split("T")[0];
        const [workers, shifts, payroll] = await Promise.all([
          apiGet<any[]>("/workers"),
          apiGet<any[]>(`/attendance/sites/today?date=${today}`),
          apiGet<any>("/payroll/summary").catch(() => null),
        ]);
        const active = workers.filter((w: any) => w.status === "active").length;
        const pending = shifts.filter((s: any) => s.status === "in_progress").length;
        setData({
          totalWorkers: workers.length,
          activeToday: active,
          pendingAttendance: pending,
          monthlyPayroll: payroll?.total_amount ?? 0,
        });
      } catch {
        setData(null);
        setError(true);
      } finally {
        setLoading(false);
      }
    }
    fetchDashboard();
  }, []);

  const stats = data
    ? [
        {
          label: "Total Workers",
          value: data.totalWorkers,
          display: (n: number) => String(n),
          icon: "group",
          color: "#475569",
          bg: "#EEF1F5",
        },
        {
          label: "Active Today",
          value: data.activeToday,
          display: (n: number) => String(n),
          icon: "check_circle",
          color: "#1F9D63",
          bg: "#E7F8EF",
          live: true,
        },
        {
          label: "Pending Attendance",
          value: data.pendingAttendance,
          display: (n: number) => String(n),
          icon: "schedule",
          color: "#F5A623",
          bg: "#FEF6E7",
        },
        {
          label: "This Month Payroll",
          value: Math.round(data.monthlyPayroll / 100000),
          display: () => `₹${(data.monthlyPayroll / 100000).toFixed(1)}L`,
          icon: "payments",
          color: "#F2703A",
          bg: "#FEF1EA",
        },
      ]
    : [];

  const menuItems = [
    { label: "Workers", icon: "group", path: "/workers", desc: "Manage worker profiles", color: "#475569", bg: "#EEF1F5" },
    { label: "Attendance", icon: "fact_check", path: "/attendance", desc: "Track daily attendance", color: "#1F9D63", bg: "#E7F8EF" },
    { label: "Payroll", icon: "payments", path: "/payroll", desc: "Process monthly wages", color: "#F2703A", bg: "#FEF1EA" },
    { label: "Reports", icon: "assessment", path: "/reports", desc: "Analytics & insights", color: "#F5A623", bg: "#FEF6E7" },
  ];

  return (
    <div className="min-h-screen" style={{ background: "#F5F5FB" }}>
      <link
        rel="stylesheet"
        href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap"
      />
      <style>{`
        * { font-family: 'Inter', sans-serif; }
        .ss-display { font-family: 'Space Grotesk', 'Inter', sans-serif; }

        @keyframes ssFadeUp {
          from { opacity: 0; transform: translateY(10px); }
          to   { opacity: 1; transform: translateY(0); }
        }
        @keyframes ssPulseRing {
          0%   { box-shadow: 0 0 0 0 rgba(31,157,99,0.45); }
          70%  { box-shadow: 0 0 0 6px rgba(31,157,99,0); }
          100% { box-shadow: 0 0 0 0 rgba(31,157,99,0); }
        }
        @keyframes ssShimmer {
          0%   { background-position: -400px 0; }
          100% { background-position: 400px 0; }
        }
        @keyframes ssSpin {
          to { transform: rotate(360deg); }
        }

        .ss-stagger { animation: ssFadeUp 0.5s ease both; }
        .ss-live-dot { animation: ssPulseRing 2s ease-in-out infinite; }
        .ss-skeleton {
          background: linear-gradient(90deg, #ECECF5 0px, #F6F6FC 40px, #ECECF5 80px);
          background-size: 800px 100%;
          animation: ssShimmer 1.4s linear infinite;
        }
        .ss-spinner {
          animation: ssSpin 0.8s linear infinite;
        }

        .ss-stat-card, .ss-menu-card {
          transition: transform 0.25s cubic-bezier(.2,.7,.3,1), box-shadow 0.25s ease, border-color 0.25s ease;
        }
        .ss-stat-card:hover {
          transform: translateY(-3px);
          box-shadow: 0 12px 24px -8px rgba(20,20,43,0.16);
        }
        .ss-menu-card:hover {
          transform: translateY(-4px);
          box-shadow: 0 16px 32px -10px rgba(20,20,43,0.18);
          border-color: rgba(242,112,58,0.35) !important;
        }
        .ss-menu-card:hover .ss-menu-arrow {
          transform: translateX(4px);
          opacity: 1;
        }
        .ss-menu-card:hover .ss-menu-icon {
          transform: scale(1.08) rotate(-3deg);
        }
        .ss-menu-icon, .ss-menu-arrow {
          transition: transform 0.25s ease, opacity 0.25s ease;
        }
        .ss-menu-arrow { opacity: 0.35; }

        .ss-icon-btn {
          transition: background 0.2s ease, transform 0.2s ease;
        }
        .ss-icon-btn:hover { background: rgba(255,255,255,0.1); transform: translateY(-1px); }
        .ss-icon-btn:active { transform: translateY(0); }

        a.ss-focus:focus-visible, button.ss-focus:focus-visible {
          outline: 2px solid #F2703A;
          outline-offset: 2px;
          border-radius: 12px;
        }

        @media (prefers-reduced-motion: reduce) {
          .ss-stagger, .ss-live-dot, .ss-skeleton, .ss-spinner,
          .ss-stat-card, .ss-menu-card, .ss-menu-icon, .ss-menu-arrow, .ss-icon-btn {
            animation: none !important;
            transition: none !important;
          }
        }
      `}</style>

      {/* Header */}
      <header
        className="sticky top-0 z-50 px-4 py-3 backdrop-blur"
        style={{ background: "rgba(26,26,46,0.96)", boxShadow: "0 2px 12px rgba(0,0,0,0.18)" }}
      >
        <div className="flex items-center justify-between max-w-7xl mx-auto">
          <div className="flex items-center gap-2.5">
            {/* logo mark with hazard-stripe accent corner — the signature detail */}
            <div
              className="relative w-8 h-8 rounded-lg flex items-center justify-center overflow-hidden shrink-0"
              style={{ background: "#F2703A" }}
            >
              <span className="material-symbols-outlined text-white text-[18px]">engineering</span>
              <div
                className="absolute -bottom-2 -right-2 w-5 h-5 rotate-45"
                style={{
                  backgroundImage:
                    "repeating-linear-gradient(45deg, rgba(255,255,255,0.55) 0 2px, transparent 2px 5px)",
                }}
              />
            </div>
            <span className="text-white font-bold text-lg ss-display tracking-tight">
              Shram Sethu
            </span>
          </div>
          <div className="flex items-center gap-1 sm:gap-2">
            <button
              className="ss-icon-btn ss-focus text-white w-9 h-9 rounded-full flex items-center justify-center relative"
              aria-label="Notifications"
            >
              <span className="material-symbols-outlined text-[20px]">notifications</span>
              <span
                className="absolute top-1.5 right-1.5 w-1.5 h-1.5 rounded-full"
                style={{ background: "#F2703A" }}
              />
            </button>
            <div
              className="w-8 h-8 rounded-full flex items-center justify-center text-white text-sm font-semibold ss-display"
              style={{ background: "linear-gradient(135deg, #F2703A, #F5A623)" }}
            >
              A
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto p-4 sm:p-5 md:p-6 lg:p-8">
        {/* Welcome */}
        <div className="mb-6 md:mb-8 ss-stagger">
          <h1
            className="text-xl sm:text-2xl md:text-[28px] font-bold mb-1 ss-display tracking-tight"
            style={{ color: "#14142B" }}
          >
            {getGreeting()}
          </h1>
          <p className="text-sm sm:text-base" style={{ color: "#8C8CA6" }}>
            Here's what's happening with your workforce today.
          </p>
        </div>

        {/* Stats Grid */}
        {loading ? (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 md:gap-4 mb-8 md:mb-10">
            {[0, 1, 2, 3].map((i) => (
              <div
                key={i}
                className="bg-white p-4 rounded-2xl border"
                style={{ borderColor: "rgba(20,20,43,0.06)" }}
              >
                <div className="w-9 h-9 rounded-full ss-skeleton mb-3" />
                <div className="h-3 w-20 rounded ss-skeleton mb-2" />
                <div className="h-5 w-12 rounded ss-skeleton" />
              </div>
            ))}
          </div>
        ) : error ? (
          <div
            className="mb-8 md:mb-10 bg-white rounded-2xl border p-6 text-center"
            style={{ borderColor: "rgba(20,20,43,0.06)" }}
          >
            <span className="material-symbols-outlined text-3xl mb-2 block" style={{ color: "#F5A623" }}>
              cloud_off
            </span>
            <p className="font-semibold mb-1" style={{ color: "#14142B" }}>
              Couldn't load dashboard data
            </p>
            <p className="text-sm" style={{ color: "#8C8CA6" }}>
              Check your connection and refresh the page to try again.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 md:gap-4 mb-8 md:mb-10">
            {stats.map((stat, i) => (
              <StatCard key={stat.label} stat={stat} delay={i * 60} />
            ))}
          </div>
        )}

        {/* Quick Actions */}
        <h2
          className="text-base sm:text-lg font-semibold mb-4 ss-display tracking-tight"
          style={{ color: "#14142B" }}
        >
          Quick Actions
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 md:gap-4">
          {menuItems.map((item, i) => (
            <Link
              key={item.label}
              to={item.path}
              className="ss-menu-card ss-focus ss-stagger bg-white p-5 rounded-2xl border block"
              style={{
                boxShadow: "0 1px 3px rgba(20,20,43,0.06)",
                borderColor: "rgba(20,20,43,0.06)",
                animationDelay: `${120 + i * 60}ms`,
              }}
            >
              <div className="flex items-start justify-between mb-4">
                <span
                  className="ss-menu-icon w-11 h-11 rounded-xl flex items-center justify-center"
                  style={{ background: item.bg }}
                >
                  <span className="material-symbols-outlined text-[20px]" style={{ color: item.color }}>
                    {item.icon}
                  </span>
                </span>
                <span
                  className="ss-menu-arrow material-symbols-outlined text-[18px]"
                  style={{ color: "#8C8CA6" }}
                >
                  arrow_forward
                </span>
              </div>
              <p className="font-semibold mb-1" style={{ color: "#14142B" }}>
                {item.label}
              </p>
              <p className="text-xs leading-relaxed" style={{ color: "#8C8CA6" }}>
                {item.desc}
              </p>
            </Link>
          ))}
        </div>
      </main>
    </div>
  );
}

function StatCard({
  stat,
  delay,
}: {
  stat: {
    label: string;
    value: number;
    display: (n: number) => string;
    icon: string;
    color: string;
    bg: string;
    live?: boolean;
  };
  delay: number;
}) {
  const animated = useCountUp(stat.value);

  return (
    <div
      className="ss-stat-card ss-stagger bg-white p-4 sm:p-5 rounded-2xl border"
      style={{
        borderColor: "rgba(20,20,43,0.06)",
        boxShadow: "0 1px 3px rgba(20,20,43,0.06)",
        animationDelay: `${delay}ms`,
      }}
    >
      <div className="flex items-center justify-between mb-3">
        <span
          className="w-9 h-9 rounded-full flex items-center justify-center"
          style={{ background: stat.bg }}
        >
          <span className="material-symbols-outlined text-[18px]" style={{ color: stat.color }}>
            {stat.icon}
          </span>
        </span>
        {stat.live && (
          <span className="flex items-center gap-1.5">
            <span className="ss-live-dot w-2 h-2 rounded-full" style={{ background: "#1F9D63" }} />
          </span>
        )}
      </div>
      <p className="text-xs font-medium mb-1" style={{ color: "#8C8CA6" }}>
        {stat.label}
      </p>
      <p className="text-lg sm:text-xl font-bold ss-display tabular-nums" style={{ color: "#14142B" }}>
        {stat.display(animated)}
      </p>
    </div>
  );
}