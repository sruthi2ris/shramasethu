export default function AuthBrand({ showTagline = true }: { showTagline?: boolean }) {
  return (
    <div className="mb-3 flex flex-col items-center text-center">
      <div className="relative mb-2 flex items-center justify-center" style={{ width: 140, height: 140 }}>
        <span
          className="material-symbols-outlined text-[#adc6ff] absolute"
          style={{ fontSize: 120, fontVariationSettings: '"FILL" 0, "wght" 400, "GRAD" 0, "opsz" 48', animation: "rotate-gear 20s linear infinite" }}
        >
          settings
        </span>
        <span className="material-symbols-outlined text-white absolute" style={{ fontSize: 56, fontVariationSettings: '"FILL" 0, "wght" 400, "GRAD" 0, "opsz" 48' }}>
          groups
        </span>
      </div>
      <div className="flex flex-col items-center">
        <h1
          className="text-white font-bold tracking-[0.15em]"
          style={{ fontFamily: "'Work Sans', sans-serif", fontSize: "clamp(24px, 4vw, 48px)" }}
        >
          WORKFORCE
        </h1>
        <div className="flex items-center gap-2 w-full mt-1">
          <div className="h-px flex-1" style={{ background: "rgba(173,198,255,0.4)" }} />
          <span
            className="text-[#adc6ff] tracking-[0.5em] text-[10px] sm:text-[12px]"
            style={{ fontFamily: "'Work Sans', sans-serif", fontWeight: 300 }}
          >
            LABOUR
          </span>
          <div className="h-px flex-1" style={{ background: "rgba(173,198,255,0.4)" }} />
        </div>
        {showTagline && (
          <p className="mt-1 text-[10px] sm:text-xs tracking-widest" style={{ color: "rgba(194,198,214,0.8)" }}>
            Building Strength. Building Future.
          </p>
        )}
      </div>
    </div>
  );
}
