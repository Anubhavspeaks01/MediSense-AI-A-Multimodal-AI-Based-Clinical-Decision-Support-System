import type { AbnormalityStatus, ModuleAvailability } from '../../types/api';

type BadgeVariant = ModuleAvailability | AbnormalityStatus | 'info';

const STYLE_MAP: Record<BadgeVariant, string> = {
  ready: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  normal: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  partial: 'bg-amber-50 text-amber-800 ring-amber-200',
  low: 'bg-amber-50 text-amber-800 ring-amber-200',
  high: 'bg-rose-50 text-rose-700 ring-rose-200',
  not_configured: 'bg-slate-100 text-slate-700 ring-slate-200',
  indeterminate: 'bg-slate-100 text-slate-700 ring-slate-200',
  info: 'bg-sky-50 text-sky-700 ring-sky-200',
};

const LABEL_MAP: Record<BadgeVariant, string> = {
  ready: 'Ready',
  partial: 'Partial',
  not_configured: 'Setup Required',
  low: 'Low',
  normal: 'Normal',
  high: 'High',
  indeterminate: 'Indeterminate',
  info: 'Info',
};

interface StatusBadgeProps {
  variant: BadgeVariant;
  label?: string;
}

export function StatusBadge({ variant, label }: StatusBadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset ${STYLE_MAP[variant]}`}
    >
      {label ?? LABEL_MAP[variant]}
    </span>
  );
}
