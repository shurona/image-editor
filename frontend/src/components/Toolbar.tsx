import type { EditorMode } from '../types';

interface Props {
  mode: EditorMode;
  onModeChange: (mode: EditorMode) => void;
  selectionCount: number;
  onClearSelections: () => void;
  onInpaint: () => void;
  onApply: () => void;
  onDownload: () => void;
  hasProcessed: boolean;
  loading: boolean;
  hasImage: boolean;
}

export function Toolbar({
  mode,
  onModeChange,
  selectionCount,
  onClearSelections,
  onInpaint,
  onApply,
  onDownload,
  hasProcessed,
  loading,
  hasImage,
}: Props) {
  if (!hasImage) return null;

  return (
    <div className="toolbar">
      <div className="toolbar-group">
        <button
          className={mode === 'select' ? 'active' : ''}
          onClick={() => onModeChange('select')}
        >
          텍스트 선택
        </button>
        <button
          className={mode === 'brightness' ? 'active' : ''}
          onClick={() => onModeChange('brightness')}
        >
          밝기 조절
        </button>
      </div>

      {mode === 'select' && (
        <div className="toolbar-group">
          <span className="selection-count">{selectionCount}개 영역 선택됨</span>
          <button onClick={onClearSelections} disabled={selectionCount === 0}>
            선택 초기화
          </button>
          <button
            className="primary"
            onClick={onInpaint}
            disabled={selectionCount === 0 || loading}
          >
            {loading ? '처리 중...' : '텍스트 제거'}
          </button>
        </div>
      )}

      {hasProcessed && (
        <div className="toolbar-group">
          <button className="apply" onClick={onApply}>
            적용
          </button>
          <button className="primary" onClick={onDownload}>
            다운로드
          </button>
        </div>
      )}
    </div>
  );
}
