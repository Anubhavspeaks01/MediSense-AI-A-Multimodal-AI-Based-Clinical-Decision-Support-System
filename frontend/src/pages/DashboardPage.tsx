import { Link } from 'react-router-dom';
import {
  ArrowRight,
  FileText,
  MessageSquareText,
  RefreshCw,
  ScanLine,
  Server,
} from 'lucide-react';
import { DisclaimerBanner } from '../components/common/DisclaimerBanner';
import { ErrorAlert } from '../components/common/ErrorAlert';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { PageHeader } from '../components/common/PageHeader';
import { StatusBadge } from '../components/common/StatusBadge';
import { useSessionActivity } from '../context/SessionActivityContext';
import { useSystemStatus } from '../context/SystemStatusContext';

export function DashboardPage() {
  const { status, loading, error, refresh } = useSystemStatus();
  const { activities, clearActivities } = useSessionActivity();

  const moduleCards = [
    {
      key: 'xray' as const,
      title: 'Chest X-ray Analysis',
      description: 'Upload PNG/JPEG radiographs for DenseNet121 + Grad-CAM evaluation.',
      to: '/xray',
      icon: ScanLine,
    },
    {
      key: 'laboratory' as const,
      title: 'Laboratory Report Intelligence',
      description: 'Extract values, units, and printed reference intervals from PDF or image reports.',
      to: '/laboratory',
      icon: FileText,
    },
    {
      key: 'chatbot' as const,
      title: 'Bilingual Medical RAG Chatbot',
      description: 'Ask general health questions in Hindi or English backed by retrieved citations.',
      to: '/chatbot',
      icon: MessageSquareText,
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Clinical AI Dashboard"
        subtitle="Unified workspace for imaging analysis, laboratory report extraction, and grounded medical Q&A."
        actions={
          <button
            type="button"
            onClick={() => void refresh()}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
            Refresh Status
          </button>
        }
      />

      <DisclaimerBanner compact />

      {error && <ErrorAlert title="Backend status unavailable" message={error} />}

      {loading && !status && (
        <div className="rounded-xl border border-slate-200 bg-white p-6">
          <LoadingSpinner label="Checking backend module readiness..." />
        </div>
      )}

      <section className="grid gap-5 md:grid-cols-3" aria-label="Module availability cards">
        {moduleCards.map(({ key, title, description, to, icon: Icon }) => {
          const mod = status?.modules[key];
          return (
            <article
              key={key}
              className="flex flex-col rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="rounded-lg bg-clinical-50 p-2 text-clinical-700">
                  <Icon className="h-5 w-5" aria-hidden="true" />
                </div>
                {mod ? (
                  <StatusBadge variant={mod.status} />
                ) : (
                  <StatusBadge variant="indeterminate" label="Offline" />
                )}
              </div>
              <h2 className="mt-4 text-base font-semibold text-slate-900">{title}</h2>
              <p className="mt-1.5 flex-1 text-sm text-slate-600">
                {mod ? mod.summary : description}
              </p>
              <Link
                to={to}
                className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-clinical-700 hover:text-clinical-800"
              >
                Open module
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            </article>
          );
        })}
      </section>

      <section className="grid gap-5 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-slate-900">Session Activity</h2>
            {activities.length > 0 && (
              <button
                type="button"
                onClick={clearActivities}
                className="text-xs font-medium text-slate-500 hover:text-slate-800"
              >
                Clear
              </button>
            )}
          </div>
          {activities.length === 0 ? (
            <p className="mt-3 text-sm text-slate-500">
              No analyses run in this browser session yet. Activity is tracked in memory only and
              never persisted with patient data.
            </p>
          ) : (
            <ul className="mt-3 divide-y divide-slate-100">
              {activities.map((item) => (
                <li key={item.id} className="flex items-center justify-between py-2.5 text-sm">
                  <div>
                    <span className="font-medium text-slate-900">{item.action}</span>
                    <span className="ml-2 text-xs text-slate-500">{item.outcome}</span>
                  </div>
                  <span className="text-xs text-slate-400">{item.timestamp}</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center gap-2">
            <Server className="h-4 w-4 text-clinical-700" aria-hidden="true" />
            <h2 className="text-base font-semibold text-slate-900">System Snapshot</h2>
          </div>
          {status ? (
            <dl className="mt-3 grid grid-cols-2 gap-3 text-sm">
              <div className="rounded-lg bg-slate-50 p-3">
                <dt className="text-xs text-slate-500">API Version</dt>
                <dd className="mt-0.5 font-semibold text-slate-900">{status.version}</dd>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <dt className="text-xs text-slate-500">Environment</dt>
                <dd className="mt-0.5 font-semibold capitalize text-slate-900">
                  {status.environment}
                </dd>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <dt className="text-xs text-slate-500">Max Upload</dt>
                <dd className="mt-0.5 font-semibold text-slate-900">
                  {status.upload_limits.max_upload_size_mb} MB
                </dd>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <dt className="text-xs text-slate-500">Privacy Mode</dt>
                <dd className="mt-0.5 font-semibold text-slate-900">Ephemeral</dd>
              </div>
            </dl>
          ) : (
            <p className="mt-3 text-sm text-slate-500">
              Start the FastAPI backend on port 8000 to view live system status.
            </p>
          )}
        </div>
      </section>
    </div>
  );
}
