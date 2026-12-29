import { Loader2 } from 'lucide-react';

export function LoadingSpinner({ label = 'Processing...' }: { label?: string }) {
  return (
    <div className="inline-flex items-center gap-2 text-sm text-slate-600" role="status">
      <Loader2 className="h-4 w-4 animate-spin text-clinical-600" aria-hidden="true" />
      <span>{label}</span>
    </div>
  );
}
