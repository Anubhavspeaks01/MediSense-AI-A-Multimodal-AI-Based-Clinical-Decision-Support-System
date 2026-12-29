import { useEffect, useState } from 'react';
import { Download, ScanLine } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { DisclaimerBanner } from '../components/common/DisclaimerBanner';
import { ErrorAlert } from '../components/common/ErrorAlert';
import { FileDropzone } from '../components/common/FileDropzone';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { PageHeader } from '../components/common/PageHeader';
import { SetupRequiredCard } from '../components/common/SetupRequiredCard';
import { StatusBadge } from '../components/common/StatusBadge';
import { useSessionActivity } from '../context/SessionActivityContext';
import { useSystemStatus } from '../context/SystemStatusContext';
import { extractApiErrorMessage } from '../services/api';
import { analyzeXrayImage } from '../services/xrayService';
import type { XrayAnalysisResponse } from '../types/api';
import { downloadJson, formatPercent } from '../utils/format';

export function XrayPage() {
  const { status: sysStatus } = useSystemStatus();
  const { recordActivity } = useSessionActivity();

  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<XrayAnalysisResponse | null>(null);
  const [showHeatmap, setShowHeatmap] = useState(true);

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const response = await analyzeXrayImage(file);
      setResult(response);
      recordActivity({
        module: 'xray',
        action: 'X-ray Analysis',
        outcome: response.status === 'completed' ? 'Completed' : 'Model not configured',
      });
    } catch (err) {
      setError(extractApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const maxSizeMb = sysStatus?.upload_limits.max_upload_size_mb ?? 10;
  const chartData =
    result?.predictions.slice(0, 10).map((item) => ({
      label: item.label.replace(/_/g, ' '),
      percent: Number((item.probability * 100).toFixed(2)),
    })) ?? [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Chest X-ray Analysis"
        subtitle="DenseNet121 multi-label thoracic abnormality classification with Grad-CAM visual explanations."
        badge={
          sysStatus ? <StatusBadge variant={sysStatus.modules.xray.status} /> : undefined
        }
      />

      <DisclaimerBanner compact />

      <div className="grid gap-6 lg:grid-cols-12">
        <section className="space-y-4 lg:col-span-5">
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="text-base font-semibold text-slate-900">Upload Radiograph</h2>
            <p className="mt-1 text-xs text-slate-500">
              Frontal chest X-rays in PNG or JPEG format. Do not upload identifiable patient files.
            </p>
            <div className="mt-4">
              <FileDropzone
                accept=".png,.jpg,.jpeg,image/png,image/jpeg"
                acceptedLabel="PNG, JPEG"
                maxSizeMb={maxSizeMb}
                selectedFile={file}
                onFileSelect={(picked) => {
                  setFile(picked);
                  setResult(null);
                  setError(null);
                }}
                disabled={loading}
              />
            </div>

            <button
              type="button"
              onClick={() => void handleAnalyze()}
              disabled={!file || loading}
              className="mt-4 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-clinical-700 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-clinical-800 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <ScanLine className="h-4 w-4" aria-hidden="true" />
              {loading ? 'Analyzing...' : 'Analyze Chest X-ray'}
            </button>
          </div>

          {previewUrl && (
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <h3 className="text-sm font-semibold text-slate-900">Input Preview</h3>
              <div className="mt-3 overflow-hidden rounded-lg bg-slate-900">
                <img
                  src={previewUrl}
                  alt="Uploaded chest radiograph preview"
                  className="max-h-80 w-full object-contain"
                />
              </div>
            </div>
          )}
        </section>

        <section className="space-y-4 lg:col-span-7">
          {loading && (
            <div className="rounded-xl border border-slate-200 bg-white p-8 text-center">
              <LoadingSpinner label="Validating radiograph and running inference pipeline..." />
            </div>
          )}

          {error && <ErrorAlert title="X-ray analysis error" message={error} />}

          {!loading && !error && !result && (
            <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center">
              <p className="text-sm font-medium text-slate-700">
                Upload a PNG or JPEG chest X-ray to run validation and analysis.
              </p>
              <p className="mt-1 text-xs text-slate-500">
                If no trained DenseNet121 checkpoint is configured, the API reports setup
                prerequisites honestly without fabricating predictions.
              </p>
            </div>
          )}

          {result && result.status === 'model_not_configured' && (
            <>
              <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-4 text-sm text-emerald-900">
                Image validated &amp; preprocessed: <strong>{result.image_metadata.format}</strong>{' '}
                · {result.image_metadata.width}×{result.image_metadata.height}px (
                {result.image_metadata.color_mode}) → resized to {result.image_metadata.resized_to}
                ×{result.image_metadata.resized_to}px.
              </div>
              <SetupRequiredCard
                title="DenseNet121 Model Weights Not Configured"
                message={result.message}
                instructions={result.setup_instructions}
              />
            </>
          )}

          {result && result.status === 'completed' && (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="text-sm text-slate-700">
                  <strong>{result.architecture}</strong> inference complete ·{' '}
                  {result.image_metadata.width}×{result.image_metadata.height}px
                </div>
                <button
                  type="button"
                  onClick={() => downloadJson('medisense-xray-result.json', result)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  <Download className="h-3.5 w-3.5" aria-hidden="true" />
                  Download JSON
                </button>
              </div>

              {result.gradcam && (
                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h3 className="text-base font-semibold text-slate-900">
                      Grad-CAM Attribution ({result.gradcam.target_label})
                    </h3>
                    <button
                      type="button"
                      onClick={() => setShowHeatmap((v) => !v)}
                      className="rounded-md border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                    >
                      {showHeatmap ? 'Show Heatmap Only' : 'Show Overlay'}
                    </button>
                  </div>
                  <div className="mt-4 grid gap-4 sm:grid-cols-2">
                    <figure>
                      <figcaption className="mb-1.5 text-xs font-medium text-slate-500">
                        Original Input
                      </figcaption>
                      {previewUrl && (
                        <img
                          src={previewUrl}
                          alt="Original radiograph"
                          className="h-64 w-full rounded-lg bg-slate-900 object-contain"
                        />
                      )}
                    </figure>
                    <figure>
                      <figcaption className="mb-1.5 text-xs font-medium text-slate-500">
                        {showHeatmap ? 'Grad-CAM Overlay' : 'Grad-CAM Heatmap'}
                      </figcaption>
                      <img
                        src={`data:image/png;base64,${
                          showHeatmap
                            ? result.gradcam.overlay_png_base64
                            : result.gradcam.heatmap_png_base64
                        }`}
                        alt="Grad-CAM visual attribution map"
                        className="h-64 w-full rounded-lg bg-slate-900 object-contain"
                      />
                    </figure>
                  </div>
                  <p className="mt-3 text-xs text-slate-500">{result.gradcam.note}</p>
                </div>
              )}

              <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
                <h3 className="text-base font-semibold text-slate-900">
                  Predicted Class Probabilities (Top 10)
                </h3>
                <div className="mt-4 h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData} layout="vertical" margin={{ left: 20, right: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis type="number" domain={[0, 100]} unit="%" />
                      <YAxis dataKey="label" type="category" width={120} tick={{ fontSize: 12 }} />
                      <Tooltip formatter={(val: number) => `${val.toFixed(1)}%`} />
                      <Bar dataKey="percent" fill="#0f766e" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <div className="mt-4 overflow-x-auto">
                  <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                    <thead className="bg-slate-50 text-slate-600">
                      <tr>
                        <th className="px-3 py-2 font-semibold">Finding</th>
                        <th className="px-3 py-2 font-semibold">Probability</th>
                        <th className="px-3 py-2 font-semibold">Threshold</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {result.predictions.map((item) => (
                        <tr key={item.label}>
                          <td className="px-3 py-2 font-medium text-slate-900">
                            {item.label.replace(/_/g, ' ')}
                          </td>
                          <td className="px-3 py-2">{formatPercent(item.probability)}</td>
                          <td className="px-3 py-2 text-slate-500">
                            {formatPercent(item.threshold)}{' '}
                            {item.above_threshold ? '(Above)' : '(Below)'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
