import { useCallback, useRef, useState } from 'react';
import type { Selection } from '../types';

const MIN_SIZE = 5;

interface UseCanvasSelectionOptions {
  enabled: boolean;
  onSelectionComplete: (selection: Selection) => void;
}

export function useCanvasSelection({ enabled, onSelectionComplete }: UseCanvasSelectionOptions) {
  const [currentSelection, setCurrentSelection] = useState<Selection | null>(null);
  const startRef = useRef<{ x: number; y: number } | null>(null);

  const getCanvasPoint = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = e.currentTarget;
    const rect = canvas.getBoundingClientRect();
    return {
      x: e.clientX - rect.left,
      y: e.clientY - rect.top,
    };
  };

  const handleMouseDown = useCallback((e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!enabled) return;
    const point = getCanvasPoint(e);
    startRef.current = point;
    setCurrentSelection({ x: point.x, y: point.y, width: 0, height: 0 });
  }, [enabled]);

  const handleMouseMove = useCallback((e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!enabled || !startRef.current) return;
    const point = getCanvasPoint(e);
    const start = startRef.current;
    setCurrentSelection({
      x: Math.min(start.x, point.x),
      y: Math.min(start.y, point.y),
      width: Math.abs(point.x - start.x),
      height: Math.abs(point.y - start.y),
    });
  }, [enabled]);

  const handleMouseUp = useCallback(() => {
    if (!enabled || !startRef.current || !currentSelection) {
      startRef.current = null;
      setCurrentSelection(null);
      return;
    }
    startRef.current = null;
    if (currentSelection.width >= MIN_SIZE && currentSelection.height >= MIN_SIZE) {
      onSelectionComplete(currentSelection);
    }
    setCurrentSelection(null);
  }, [enabled, currentSelection, onSelectionComplete]);

  return {
    currentSelection,
    handleMouseDown,
    handleMouseMove,
    handleMouseUp,
  };
}
