import { useCallback, useReducer, useRef } from 'react';
import { adjustBrightness, getImageUrl, getProcessedImageUrl, inpaintImage, uploadImage } from './api/imageApi';
import { BrightnessSlider } from './components/BrightnessSlider';
import { ImageCanvas } from './components/ImageCanvas';
import { ImagePreview } from './components/ImagePreview';
import { ImageUploader } from './components/ImageUploader';
import { Toolbar } from './components/Toolbar';
import { useCanvasSelection } from './hooks/useCanvasSelection';
import { useImageLoader } from './hooks/useImageLoader';
import type { AppAction, AppState, Selection } from './types';
import './App.css';

const initialState: AppState = {
  originalId: null,
  originalUrl: null,
  imageId: null,
  imageUrl: null,
  processedId: null,
  processedUrl: null,
  selections: [],
  currentSelection: null,
  mode: 'select',
  brightnessFactor: 1.0,
  loading: false,
  error: null,
};

function reducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
    case 'SET_IMAGE':
      return {
        ...initialState,
        originalId: action.imageId,
        originalUrl: action.imageUrl,
        imageId: action.imageId,
        imageUrl: action.imageUrl,
      };
    case 'SET_PROCESSED':
      return { ...state, processedId: action.imageId, processedUrl: action.imageUrl, loading: false };
    case 'APPLY_PROCESSED':
      if (!state.processedId || !state.processedUrl) return state;
      return {
        ...state,
        imageId: state.processedId,
        imageUrl: state.processedUrl,
        processedId: null,
        processedUrl: null,
        selections: [],
        brightnessFactor: 1.0,
      };
    case 'CLEAR_PROCESSED':
      return { ...state, processedId: null, processedUrl: null };
    case 'ADD_SELECTION':
      return { ...state, selections: [...state.selections, action.selection] };
    case 'SET_CURRENT_SELECTION':
      return { ...state, currentSelection: action.selection };
    case 'REMOVE_SELECTION':
      return { ...state, selections: state.selections.filter((_, i) => i !== action.index) };
    case 'CLEAR_SELECTIONS':
      return { ...state, selections: [], processedId: null, processedUrl: null };
    case 'SET_MODE':
      return { ...state, mode: action.mode, selections: [], brightnessFactor: 1.0, processedId: null, processedUrl: null };
    case 'SET_BRIGHTNESS':
      return { ...state, brightnessFactor: action.factor };
    case 'SET_LOADING':
      return { ...state, loading: action.loading };
    case 'SET_ERROR':
      return { ...state, error: action.error, loading: false };
    case 'RESET':
      return initialState;
    default:
      return state;
  }
}

function App() {
  const [state, dispatch] = useReducer(reducer, initialState);
  const debounceRef = useRef<ReturnType<typeof setTimeout>>(null);
  const { image, scaleFactor, canvasWidth, canvasHeight } = useImageLoader(state.imageUrl);

  const handleSelectionComplete = useCallback((selection: Selection) => {
    dispatch({ type: 'ADD_SELECTION', selection });
  }, []);

  const { currentSelection, handleMouseDown, handleMouseMove, handleMouseUp } =
    useCanvasSelection({
      enabled: state.mode === 'select' && !state.loading,
      onSelectionComplete: handleSelectionComplete,
    });

  const handleUpload = useCallback(async (file: File) => {
    dispatch({ type: 'SET_LOADING', loading: true });
    try {
      const result = await uploadImage(file);
      dispatch({ type: 'SET_IMAGE', imageId: result.image_id, imageUrl: getImageUrl(result.image_id) });
    } catch {
      dispatch({ type: 'SET_ERROR', error: '업로드에 실패했습니다.' });
    }
  }, []);

  const handleInpaint = useCallback(async () => {
    if (!state.imageId || state.selections.length === 0) return;
    dispatch({ type: 'SET_LOADING', loading: true });
    try {
      const scaledSelections = state.selections.map(s => ({
        x: Math.round(s.x * scaleFactor),
        y: Math.round(s.y * scaleFactor),
        width: Math.round(s.width * scaleFactor),
        height: Math.round(s.height * scaleFactor),
      }));
      const result = await inpaintImage(state.imageId, scaledSelections);
      dispatch({
        type: 'SET_PROCESSED',
        imageId: result.image_id,
        imageUrl: getProcessedImageUrl(result.image_id),
      });
    } catch {
      dispatch({ type: 'SET_ERROR', error: '텍스트 제거에 실패했습니다.' });
    }
  }, [state.imageId, state.selections, scaleFactor]);

  const handleApply = useCallback(() => {
    dispatch({ type: 'APPLY_PROCESSED' });
  }, []);

  const handleBrightnessChange = useCallback((factor: number) => {
    dispatch({ type: 'SET_BRIGHTNESS', factor });
  }, []);

  const handleBrightnessEnd = useCallback((factor: number) => {
    if (!state.imageId) return;
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(async () => {
      dispatch({ type: 'SET_LOADING', loading: true });
      try {
        const result = await adjustBrightness(state.imageId!, factor);
        dispatch({
          type: 'SET_PROCESSED',
          imageId: result.image_id,
          imageUrl: getProcessedImageUrl(result.image_id),
        });
      } catch {
        dispatch({ type: 'SET_ERROR', error: '밝기 조절에 실패했습니다.' });
      }
    }, 300);
  }, [state.imageId]);

  const handleDownload = useCallback(() => {
    if (!state.processedUrl) return;
    const a = document.createElement('a');
    a.href = state.processedUrl;
    a.download = `edited_${state.processedId}.jpg`;
    a.click();
  }, [state.processedUrl, state.processedId]);

  return (
    <div className="app">
      <header className="app-header">
        <h1>Image Editor</h1>
        {state.imageId && (
          <button className="new-image-btn" onClick={() => dispatch({ type: 'RESET' })}>
            새 이미지
          </button>
        )}
      </header>

      {state.error && (
        <div className="error-banner">
          {state.error}
          <button onClick={() => dispatch({ type: 'SET_ERROR', error: null })}>닫기</button>
        </div>
      )}

      {!state.imageId ? (
        <ImageUploader onUpload={handleUpload} loading={state.loading} />
      ) : (
        <div className="editor">
          <Toolbar
            mode={state.mode}
            onModeChange={(mode) => dispatch({ type: 'SET_MODE', mode })}
            selectionCount={state.selections.length}
            onClearSelections={() => dispatch({ type: 'CLEAR_SELECTIONS' })}
            onInpaint={handleInpaint}
            onApply={handleApply}
            onDownload={handleDownload}
            hasProcessed={!!state.processedId}
            loading={state.loading}
            hasImage={!!state.imageId}
          />

          {state.mode === 'brightness' && (
            <BrightnessSlider
              value={state.brightnessFactor}
              onChange={handleBrightnessChange}
              onChangeEnd={handleBrightnessEnd}
              disabled={state.loading}
            />
          )}

          <div className="canvas-container">
            <ImageCanvas
              image={image}
              canvasWidth={canvasWidth}
              canvasHeight={canvasHeight}
              selections={state.selections}
              currentSelection={currentSelection}
              selectionEnabled={state.mode === 'select'}
              brightnessFactor={state.brightnessFactor}
              showBrightnessPreview={state.mode === 'brightness' && !state.processedUrl}
              onMouseDown={handleMouseDown}
              onMouseMove={handleMouseMove}
              onMouseUp={handleMouseUp}
            />
            {state.loading && <div className="loading-overlay">처리 중...</div>}
          </div>

          {state.processedUrl && state.imageUrl && (
            <ImagePreview
              originalUrl={state.originalUrl!}
              processedUrl={state.processedUrl}
            />
          )}
        </div>
      )}
    </div>
  );
}

export default App;
