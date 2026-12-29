import { CheckCircle2, RefreshCw, XCircle } from 'lucide-react';
import { ErrorAlert } from '../components/common/ErrorAlert';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { PageHeader } from '../components/common/PageHeader';
import { StatusBadge } from '../components/common/StatusBadge';
import { useSystemStatus } from '../context/SystemStatusContext';

export function SettingsPage() {
  const { status, loading, error, refresh } = useSystemStatus();

  return (
    <div className="space-y-6">
      <PageHeader
        title="System Status & Configuration"
        subtitle="Live diagnostic view of backend availability, optional ML dependencies, and upload guardrails."
        actions={
          <button
            type="button"
            onClick={() => void refresh()}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
            Refresh
          </button>
        }
      />

      {error && <ErrorAlert title="Cannot connect to backend" message={error} />}
      {loading && !status && <LoadingSpinner label="Querying /api/v1/system/status..." />}

      {status && (
        <>
          <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <p className="text-xs text-slate-500">Application</p>
              <p className="mt-1 text-sm font-semibold text-slate-900">{status.app_name}</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <p className="text-xs text-slate-500">Version / Python</p>
              <p className="mt-1 text-sm font-semibold text-slate-900">
                v{status.version} · Python {status.python_version}
              </p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <p className="text-xs text-slate-500">Upload Limits</p>
              <p className="mt-1 text-sm font-semibold text-slate-900">
                {status.upload_limits.max_upload_size_mb} MB · {status.upload_limits.max_pdf_pages}{' '}
                PDF pages
              </p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <p className="text-xs text-slate-500">Privacy Mode</p>
              <p className="mt-1 text-sm font-semibold text-slate-900">{status.privacy_mode}</p>
            </div>
          </section>

          <div className="space-y-4">
            {Object.entries(status.modules).map(([key, mod]) => (
              <section
                key={key}
                className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h2 className="text-base font-semibold text-slate-900">{mod.name}</h2>
                    <p className="mt-0.5 text-sm text-slate-600">{mod.summary}</p>
                  </div>
                  <StatusBadge variant={mod.status} />
                </div>

                <div className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
                  {Object.entries(mod.capabilities).map(([cap, ok]) => (
                    <div
                      key={cap}
                      className="flex items-center gap-2 rounded-lg bg-slate-50 px-3 py-2 text-xs"
                    >
                      {ok ? (
                        <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" />
                      ) : (
                        <XCircle className="h-4 w-4 shrink-0 text-slate-400" />
                      )}
                      <span className="text-slate-700">{cap.replace(/_/g, ' ')}</span>
                    </div>
                  ))}
                </div>

                {mod.missing_requirements.length > 0 && (
                  <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50/70 p-3.5 text-xs text-amber-900">
                    <p className="font-semibold">Missing Prerequisites</p>
                    <ul className="mt-1.5 list-disc space-y-1 pl-4">
                      {mod.missing_requirements.map((req, idx) => (
                        <li key={idx}>{req}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </section>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
