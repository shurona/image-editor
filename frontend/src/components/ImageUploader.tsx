import { useCallback, useRef, useState } from 'react';

interface Props {
  onUpload: (file: File) => void;
  loading: boolean;
}

export function ImageUploader({ onUpload, loading }: Props) {
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback((file: File) => {
    if (!file.type.startsWith('image/')) return;
    if (file.size > 20 * 1024 * 1024) {
      alert('파일 크기가 20MB를 초과합니다.');
      return;
    }
    onUpload(file);
  }, [onUpload]);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }, [handleFile]);

  return (
    <div
      className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        hidden
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) handleFile(file);
          e.target.value = '';
        }}
      />
      {loading ? (
        <p>업로드 중...</p>
      ) : (
        <>
          <p className="upload-icon">📁</p>
          <p>이미지를 드래그하거나 클릭하여 선택하세요</p>
          <p className="upload-hint">JPG, PNG, GIF, WebP (최대 20MB)</p>
        </>
      )}
    </div>
  );
}
