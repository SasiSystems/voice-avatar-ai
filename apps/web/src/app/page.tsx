"use client";

import { useEffect, useState } from "react";
import { checkApiHealth } from "../lib/health";

type ServiceState = "checking" | "online" | "offline";

const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function Home() {
  const [serviceState, setServiceState] = useState<ServiceState>("checking");

  useEffect(() => {
    let active = true;

    void checkApiHealth(apiBaseUrl).then((healthy) => {
      if (active) {
        setServiceState(healthy ? "online" : "offline");
      }
    });

    return () => {
      active = false;
    };
  }, []);

  const serviceLabel = {
    checking: "Checking API",
    online: "API online",
    offline: "API unavailable",
  }[serviceState];
  const indicatorClass =
    serviceState === "online"
      ? "h-2 w-2 rounded-full bg-emerald-400"
      : "h-2 w-2 rounded-full bg-amber-300";

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-6xl flex-col px-6 py-8 sm:px-10">
      <header className="flex items-center justify-between">
        <a className="text-sm font-semibold tracking-[0.2em] text-slate-200" href="/">
          VOICE AVATAR AI
        </a>
        <p aria-live="polite" className="flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] px-3 py-2 text-xs text-slate-300" role="status">
          <span aria-hidden="true" className={indicatorClass} />
          {serviceLabel}
        </p>
      </header>

      <section className="my-auto grid gap-10 py-20 md:grid-cols-[1.1fr_0.9fr] md:items-center">
        <div>
          <p className="mb-5 text-xs font-medium uppercase tracking-[0.28em] text-cyan-300">
            Phase 1 · Foundation
          </p>
          <h1 className="max-w-2xl text-5xl font-semibold leading-[1.05] tracking-tight text-white sm:text-7xl">
            A voice that meets you in the moment.
          </h1>
          <p className="mt-6 max-w-xl text-base leading-7 text-slate-400 sm:text-lg">
            The service foundation is running. Conversation controls and the client rendered avatar
            arrive in the next build phases.
          </p>
        </div>

        <div className="rounded-3xl border border-white/10 bg-gradient-to-br from-slate-900/90 to-slate-950/90 p-8 shadow-2xl shadow-cyan-950/20 sm:p-10">
          <div className="mb-8 flex items-center gap-3">
            <span aria-hidden="true" className="h-px w-8 bg-cyan-300" />
            <p className="text-xs uppercase tracking-[0.24em] text-slate-400">System status</p>
          </div>
          <p className="text-2xl font-medium text-white">Foundation services</p>
          <p className="mt-3 text-sm leading-6 text-slate-400">
            This screen reports the real API health endpoint. No conversation or avatar response is
            simulated.
          </p>
          <div className="mt-8 border-t border-white/10 pt-5">
            <p className="text-xs uppercase tracking-[0.18em] text-slate-500">API</p>
            <p className="mt-2 text-sm text-slate-200" data-testid="api-state">
              {serviceLabel}
            </p>
          </div>
        </div>
      </section>

      <footer className="flex flex-col gap-2 border-t border-white/10 py-5 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
        <p>AI voice interaction will be clearly identified before the first conversation.</p>
        <a className="text-slate-400 underline-offset-4 hover:underline" href="/api-health">
          API health details
        </a>
      </footer>
    </main>
  );
}