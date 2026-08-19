interface Props {
  page: number;
  pages: number;
  total: number;
  onPageChange: (page: number) => void;
}

export function Pagination({ page, pages, total, onPageChange }: Props) {
  if (pages <= 1) return null;
  return (
    <div className="flex items-center justify-between px-1 py-3 text-xs text-slate-500">
      <span>{total} total records</span>
      <div className="flex items-center gap-2">
        <button
          className="btn-secondary !px-2 !py-1 text-xs"
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
        >
          Prev
        </button>
        <span>
          Page {page} of {pages}
        </span>
        <button
          className="btn-secondary !px-2 !py-1 text-xs"
          disabled={page >= pages}
          onClick={() => onPageChange(page + 1)}
        >
          Next
        </button>
      </div>
    </div>
  );
}
