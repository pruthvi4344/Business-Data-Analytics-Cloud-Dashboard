export function DemoBanner() {
  return (
    <div className="flex items-center justify-center gap-2 border-b border-cyan-500/20 bg-cyan-500/10 px-4 py-1.5 text-xs text-cyan-300">
      <span className="font-semibold uppercase tracking-wide">Demo mode</span>
      <span className="text-cyan-300/80">
        All data is synthetic and safe to explore. Nothing here represents a real business.
      </span>
    </div>
  );
}
