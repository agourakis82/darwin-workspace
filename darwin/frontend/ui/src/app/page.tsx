export default function Home() {
  return (
    <main className="min-h-screen bg-darwin-bg flex items-center justify-center p-24">
      <div className="glass p-12 rounded-2xl max-w-4xl">
        <h1 className="text-5xl font-bold gradient-text-primary mb-6">
          DARWIN Meta-Research Brain
        </h1>

        <p className="text-darwin-text-muted text-lg mb-8">
          Next.js 15.5 + React 19 + Tailwind v4 + Three.js
        </p>

        <div className="grid grid-cols-2 gap-4">
          <div className="bg-darwin-surface p-6 rounded-lg border border-darwin-border">
            <h3 className="text-darwin-primary font-semibold mb-2">Stack Moderna 2025</h3>
            <p className="text-sm text-darwin-text-muted">Turbopack + React Compiler + oklch colors</p>
          </div>

          <div className="bg-darwin-surface p-6 rounded-lg border border-darwin-border">
            <h3 className="text-darwin-accent font-semibold mb-2">Design System</h3>
            <p className="text-sm text-darwin-text-muted">Glass morphism + 3D visualizations</p>
          </div>
        </div>

        <div className="mt-8 animate-pulse-glow">
          <button className="bg-gradient-primary px-8 py-3 rounded-lg font-semibold text-white hover:scale-105 transition-transform">
            Começar Agora 🚀
          </button>
        </div>
      </div>
    </main>
  )
}
