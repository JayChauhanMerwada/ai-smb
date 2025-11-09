'use client';

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-5xl font-bold mb-4">AI Project Manager</h1>
        <p className="text-xl text-slate-400 mb-8">
          AI-powered project management for teams
        </p>
        <div className="space-x-4">
          <a
            href="/dashboard"
            className="inline-block bg-blue-600 hover:bg-blue-700 px-8 py-3 rounded-lg font-semibold transition"
          >
            Dashboard
          </a>
          <a
            href="/login"
            className="inline-block bg-slate-700 hover:bg-slate-600 px-8 py-3 rounded-lg font-semibold transition"
          >
            Login
          </a>
        </div>
      </div>
    </main>
  );
}