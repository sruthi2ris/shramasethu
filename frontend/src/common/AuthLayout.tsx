import { ReactNode } from "react";

export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <main className="relative min-h-screen flex items-center justify-start p-4">
      <div className="fixed inset-0 z-0">
        <div className="absolute inset-0 bg-black/40 z-10" />
        <div
          className="w-full h-full bg-cover bg-center"
          style={{
            backgroundImage:
              "url('https://lh3.googleusercontent.com/aida-public/AB6AXuDb6Iaqt7ZRW9r3mZKpMndOw7lzN_9SkltNOnXjdLQxVU6hSNdwWHSqsVlAX0rryKo4PROYgyjkCxt1B6Pzhoqd3b4FTmtWQzdjiP-0u-AmcjMLoBBh8NysqXPypl_WRXewdPabktCK2inqpCcw_jySFuv8bOfFjM8jHMaC06rRJgTwb-v3AHEyNhOhJ5fEzg6V1MPMQOPvAw5B3U6PrW3cTFefsONRxuRhzsrq1VLoc0KvTlUpS6664htBqy6iPOtkTs2L4RUqyCw')",
            backgroundPosition: "center right",
          }}
        />
      </div>

      <div className="relative z-20 w-full max-w-[500px] md:max-w-[600px] lg:max-w-[680px] ml-8">
        <div
          className="w-full flex flex-col items-center px-5 py-1 sm:px-6 sm:py-2 md:px-10 md:py-3 lg:px-12 lg:py-4"
          style={{
            borderRadius: "clamp(24px, 3vw, 48px)",
            background: "rgba(255, 255, 255, 0.06)",
            backdropFilter: "blur(30px)",
            WebkitBackdropFilter: "blur(30px)",
            border: "1px solid rgba(255, 255, 255, 0.20)",
            boxShadow: "0 8px 32px 0 rgba(0, 0, 0, 0.35)",
          }}
        >
          {children}
        </div>
      </div>
    </main>
  );
}
