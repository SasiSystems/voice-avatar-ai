export default function ApiHealthPage() {
  return (
    <main className="mx-auto min-h-screen max-w-3xl px-6 py-16 sm:px-10">
      <a className="text-sm text-cyan-300 underline-offset-4 hover:underline" href="/">
        Voice Avatar AI
      </a>
      <h1 className="mt-10 text-4xl font-semibold tracking-tight text-white">API health check</h1>
      <p className="mt-4 text-slate-400">
        The homepage checks the live API endpoint and reports whether it responds successfully.
      </p>
      <p className="mt-8 rounded-xl border border-white/10 bg-white/[0.04] p-4 text-sm text-slate-300">
        Endpoint: <span className="font-mono">GET /health</span>
      </p>
    </main>
  );
}