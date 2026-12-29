import { Wrench } from 'lucide-react';

interface SetupRequiredCardProps {
  title: string;
  message: string;
  instructions: string[];
}

export function SetupRequiredCard({ title, message, instructions }: SetupRequiredCardProps) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-start gap-3">
        <div className="rounded-lg bg-slate-100 p-2 text-slate-700">
          <Wrench className="h-5 w-5" aria-hidden="true" />
        </div>
        <div className="min-w-0 flex-1">
          <h3 className="text-base font-semibold text-slate-900">{title}</h3>
          <p className="mt-1 text-sm leading-relaxed text-slate-600">{message}</p>
          {instructions.length > 0 && (
            <div className="mt-4 rounded-lg border border-slate-200 bg-slate-50 p-3.5">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Setup Prerequisites
              </p>
              <ul className="mt-2 space-y-1.5 text-xs text-slate-700">
                {instructions.map((step, idx) => (
                  <li key={idx} className="font-mono leading-relaxed">
                    {step}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
