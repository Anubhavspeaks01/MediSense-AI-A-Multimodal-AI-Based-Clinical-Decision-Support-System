import { useCallback, useRef, useState, type DragEvent } from 'react';
import { FileUp, X } from 'lucide-react';
import { formatFileSize } from '../../utils/format';

interface FileDropzoneProps {
  accept: string;
  acceptedLabel: string;
  maxSizeMb: number;
  selectedFile: File | null;
  onFileSelect: (file: File | null) => void;
  disabled?: boolean;
}

export function FileDropzone({
  accept,
  acceptedLabel,
  maxSizeMb,
  selectedFile,
  onFileSelect,
  disabled = false,
}: FileDropzoneProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragging, setDragging] = useState(false);

  const handleDrop = useCallback(
    (event: DragEvent<HTMLDivElement>) => {
      event.preventDefault();
      setDragging(false);
      if (disabled) return;
      const dropped = event.dataTransfer.files?.[0];
      if (dropped) onFileSelect(dropped);
    },
    [disabled, onFileSelect],
  );

  return (
    <div className="space-y-3">
      <div
        role="button"
        tabIndex={disabled ? -1 : 0}
        aria-label={`Upload file (${acceptedLabel})`}
        onClick={() => !disabled && inputRef.current?.click()}
        onKeyDown={(e) => {
          if (!disabled && (e.key === 'Enter' || e.key === ' ')) {
            e.preventDefault();
            inputRef.current?.click();
          }
        }}
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled) setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-9 text-center transition ${
          dragging
            ? 'border-clinical-600 bg-clinical-50'
            : 'border-slate-300 bg-white hover:border-clinical-500 hover:bg-slate-50/70'
        } ${disabled ? 'cursor-not-allowed opacity-60' : ''}`}
      >
        <div className="mb-3 rounded-full bg-clinical-50 p-3 text-clinical-700">
          <FileUp className="h-6 w-6" aria-hidden="true" />
        </div>
        <p className="text-sm font-medium text-slate-900">
          Drag and drop your file here, or <span className="text-clinical-700">browse</span>
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Supported: {acceptedLabel} · Max {maxSizeMb} MB · Processed ephemerally (not stored)
        </p>
        <input
          ref={inputRef}
          type="file"
          accept={accept}
          className="hidden"
          disabled={disabled}
          onChange={(e) => {
            const picked = e.target.files?.[0] ?? null;
            onFileSelect(picked);
            e.target.value = '';
          }}
        />
      </div>

      {selectedFile && (
        <div className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm">
          <div className="min-w-0 truncate">
            <span className="font-medium text-slate-900">{selectedFile.name}</span>
            <span className="ml-2 text-xs text-slate-500">{formatFileSize(selectedFile.size)}</span>
          </div>
          <button
            type="button"
            onClick={() => onFileSelect(null)}
            aria-label="Remove selected file"
            className="ml-3 rounded-md p-1 text-slate-500 hover:bg-slate-100 hover:text-slate-800"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      )}
    </div>
  );
}
