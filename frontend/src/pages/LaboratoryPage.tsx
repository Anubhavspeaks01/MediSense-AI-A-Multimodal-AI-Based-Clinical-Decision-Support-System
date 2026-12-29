import { useEffect, useState } from 'react';
import { ChevronDown, ChevronUp, FileText } from 'lucide-react';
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
import {
  analyzeLaboratoryReport,
  type OcrEngineOption,
} from '../services/laboratoryService';
import type { LabAnalysisResponse } from '../types/api';

export function LaboratoryPage() {
  const { status: sysStatus } = useSystemStatus();
  const { recordActivity } = useSessionActivity();

  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [ocrEngine, setOcrEngine] = useState<OcrEngineOption>('auto');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<LabAnalysisResponse | null>(null);
  const [showRawText, setShowRawText] = useState(false);

  useEffect(() => {
    if (!file || file.type === 'application/pdf') {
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
      const response = await analyzeLaboratoryReport(file, ocrEngine);
      setResult(response);
      recordActivity({
        module: 'laboratory',
        action: 'Lab Report Analysis',
        outcome:
          response.status === 'completed'
            ? `${response.summary.total} parameter(s)`
            : response.status,
      });
    } catch (err) {
      setError(extractApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const maxSizeMb = sysStatus?.upload_limits.max_upload_size_mb ?? 10;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Laboratory Report Intelligence"
        subtitle="Extract test names, values, units, and printed reference intervals from PDF or scanned reports."
        badge={
          sysStatus ? <StatusBadge variant={sysStatus.modules.laboratory.status} /> : undefined
        }
      />

      <DisclaimerBanner compact />

      <div className="grid gap-6 lg:grid-cols-12">
        <section className="space-y-4 lg:col-span-4">
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="text-base font-semibold text-slate-900">Upload Report</h2>
            <div className="mt-4">
              <FileDropzone
                accept=".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg"
                acceptedLabel="PDF, PNG, JPEG"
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

            <div className="mt-4">
              <label htmlFor="ocr-engine" className="block text-xs font-medium text-slate-700">
                OCR Engine (for scanned PDFs &amp; images)
              </label>
              <select
                id="ocr-engine"
                value={ocrEngine}
                onChange={(e) => setOcrEngine(e.target.value as OcrEngineOption)}
                className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:border-clinical-600 focus:outline-none"
              >
                <option value="auto">Auto (PaddleOCR → EasyOCR)</option>
                <option value="paddleocr">PaddleOCR (Primary)</option>
                <option value="easyocr">EasyOCR (Benchmark)</option>
                <option value="pymupdf_only">PyMuPDF Digital PDF Only</option>
              </select>
            </div>

            <button
              type="button"
              onClick={() => void handleAnalyze()}
              disabled={!file || loading}
              className="mt-4 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-clinical-700 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-clinical-800 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <FileText className="h-4 w-4" aria-hidden="true" />
              {loading ? 'Extracting...' : 'Extract Lab Parameters'}
            </button>
          </div>

          {previewUrl && (
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <h3 className="text-sm font-semibold text-slate-900">Document Preview</h3>
              <img
                src={previewUrl}
                alt="Uploaded laboratory report preview"
                className="mt-3 max-h-72 w-full rounded-lg border border-slate-200 object-contain"
              />
            </div>
          )}
        </section>

        <section className="space-y-4 lg:col-span-8">
          {loading && (
            <div className="rounded-xl border border-slate-200 bg-white p-8 text-center">
              <LoadingSpinner label="Extracting text and parsing reference intervals..." />
            </div>
          )}

          {error && <ErrorAlert title="Lab report extraction error" message={error} />}

          {!loading && !error && !result && (
            <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center">
              <p className="text-sm font-medium text-slate-700">
                Upload a digital PDF or scanned lab report image to extract structured parameters.
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Printed reference ranges and original units are always preserved verbatim.
              </p>
            </div>
          )}

          {result && result.status === 'ocr_not_configured' && (
            <SetupRequiredCard
              title="Image OCR Engine Not Installed"
              message={result.message}
              instructions={result.setup_instructions}
            />
          )}

          {result && result.status === 'no_text_extracted' && (
            <ErrorAlert title="No readable text extracted" message={result.message} />
          )}

          {result && result.status === 'completed' && (
            <>
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
                {[
                  { label: 'Extracted', value: result.summary.total, cls: 'text-slate-900' },
                  { label: 'Low', value: result.summary.low, cls: 'text-amber-700' },
                  { label: 'Normal', value: result.summary.normal, cls: 'text-emerald-700' },
                  { label: 'High', value: result.summary.high, cls: 'text-rose-700' },
                  {
                    label: 'Indeterminate',
                    value: result.summary.indeterminate,
                    cls: 'text-slate-600',
                  },
                ].map((stat) => (
                  <div
                    key={stat.label}
                    className="rounded-xl border border-slate-200 bg-white p-3.5 text-center shadow-sm"
                  >
                    <div className={`text-xl font-bold ${stat.cls}`}>{stat.value}</div>
                    <div className="text-xs text-slate-500">{stat.label}</div>
                  </div>
                ))}
              </div>

              {result.warnings.length > 0 && (
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-3.5 text-xs text-amber-900">
                  <ul className="list-disc space-y-1 pl-4">
                    {result.warnings.map((warn, idx) => (
                      <li key={idx}>{warn}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
                <div className="flex items-center justify-between border-b border-slate-200 px-5 py-3.5">
                  <h3 className="text-sm font-semibold text-slate-900">
                    Structured Results ({result.extraction_method})
                  </h3>
                  <span className="text-xs text-slate-500">
                    {result.document_format.toUpperCase()} · {result.page_count} page(s)
                  </span>
                </div>
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
                    <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                      <tr>
                        <th className="px-4 py-2.5">Test Name</th>
                        <th className="px-4 py-2.5">Value</th>
                        <th className="px-4 py-2.5">Unit</th>
                        <th className="px-4 py-2.5">Printed Range</th>
                        <th className="px-4 py-2.5">Status</th>
                        <th className="px-4 py-2.5">Confidence</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {result.parameters.length === 0 ? (
                        <tr>
                          <td colSpan={6} className="px-4 py-6 text-center text-sm text-slate-500">
                            No structured rows matched extraction patterns. Expand raw OCR text
                            below to inspect the extracted content.
                          </td>
                        </tr>
                      ) : (
                        result.parameters.map((row, idx) => (
                          <tr key={`${row.test_name}-${idx}`} className="hover:bg-slate-50/70">
                            <td className="px-4 py-3 font-medium text-slate-900">
                              {row.test_name}
                            </td>
                            <td className="px-4 py-3 font-mono text-slate-900">
                              {row.measured_value}
                            </td>
                            <td className="px-4 py-3 text-slate-600">{row.unit ?? '—'}</td>
                            <td className="px-4 py-3 font-mono text-xs text-slate-600">
                              {row.reference_range_raw ?? 'Not printed'}
                            </td>
                            <td className="px-4 py-3" title={row.status_explanation}>
                              <StatusBadge variant={row.status} />
                            </td>
                            <td className="px-4 py-3 text-xs text-slate-500">
                              {row.confidence !== null
                                ? `${(row.confidence * 100).toFixed(0)}%`
                                : 'Native text'}
                            </td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
                <button
                  type="button"
                  onClick={() => setShowRawText((v) => !v)}
                  className="flex w-full items-center justify-between px-5 py-3.5 text-sm font-medium text-slate-800 hover:bg-slate-50"
                >
                  <span>Raw OCR / Extracted Text (Debugging View)</span>
                  {showRawText ? (
                    <ChevronUp className="h-4 w-4 text-slate-500" />
                  ) : (
                    <ChevronDown className="h-4 w-4 text-slate-500" />
                  )}
                </button>
                {showRawText && (
                  <pre className="max-h-72 overflow-auto border-t border-slate-200 bg-slate-50 p-4 text-xs text-slate-700">
                    {result.ocr_text}
                  </pre>
                )}
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
