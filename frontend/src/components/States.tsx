export function Skeleton({ className = "" }: { className?: string }) {
  return <div className={`animate-pulse rounded-lg bg-navy-700/60 ${className}`} />;
}

export function EmptyState({ title, description }: { title: string; description?: string }) {
  return (
    <div className="card flex flex-col items-center justify-center gap-1 px-6 py-12 text-center">
      <p className="text-sm font-medium text-slate-200">{title}</p>
      {description && <p className="max-w-sm text-xs text-slate-500">{description}</p>}
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="card flex flex-col items-center justify-center gap-2 border-red-500/30 bg-red-500/5 px-6 py-10 text-center">
      <p className="text-sm font-medium text-red-300">Something went wrong</p>
      <p className="max-w-sm text-xs text-red-400/80">{message}</p>
      {onRetry && (
        <button className="btn-secondary mt-1 !px-3 !py-1.5 text-xs" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  );
}
