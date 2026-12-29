import { AlertTriangle } from 'lucide-react';

interface DisclaimerBannerProps {
  compact?: boolean;
  text?: string;
}

const DEFAULT_TEXT =
  'Academic Research Prototype — MediSense AI is NOT a certified medical device and must NOT be used for clinical diagnosis, treatment, or emergency decisions. Always consult a qualified healthcare professional.';

export function DisclaimerBanner({ compact = false, text = DEFAULT_TEXT }: DisclaimerBannerProps) {
  return (
    <aside
      role="note"
      aria-label="Medical safety disclaimer"
      className={`flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50/80 text-amber-900 ${
        compact ? 'px-3.5 py-2.5 text-xs' : 'p-4 text-sm'
      }`}
    >
      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" aria-hidden="true" />
      <p className="leading-relaxed">{text}</p>
    </aside>
  );
}
