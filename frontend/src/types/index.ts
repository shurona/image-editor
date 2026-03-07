export interface Selection {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface UploadResponse {
  image_id: string;
  filename: string;
}

export type EditorMode = 'select' | 'brightness';

export interface AppState {
  originalId: string | null;
  originalUrl: string | null;
  imageId: string | null;
  imageUrl: string | null;
  processedId: string | null;
  processedUrl: string | null;
  selections: Selection[];
  currentSelection: Selection | null;
  mode: EditorMode;
  brightnessFactor: number;
  loading: boolean;
  error: string | null;
}

export type AppAction =
  | { type: 'SET_IMAGE'; imageId: string; imageUrl: string }
  | { type: 'SET_PROCESSED'; imageId: string; imageUrl: string }
  | { type: 'APPLY_PROCESSED' }
  | { type: 'CLEAR_PROCESSED' }
  | { type: 'ADD_SELECTION'; selection: Selection }
  | { type: 'SET_CURRENT_SELECTION'; selection: Selection | null }
  | { type: 'REMOVE_SELECTION'; index: number }
  | { type: 'CLEAR_SELECTIONS' }
  | { type: 'SET_MODE'; mode: EditorMode }
  | { type: 'SET_BRIGHTNESS'; factor: number }
  | { type: 'SET_LOADING'; loading: boolean }
  | { type: 'SET_ERROR'; error: string | null }
  | { type: 'RESET' };
