import { useEffect, useRef } from 'react';
import type { Selection } from '../types';

interface Props {
  image: HTMLImageElement | null;
  canvasWidth: number;
  canvasHeight: number;
  selections: Selection[];
  currentSelection: Selection | null;
  selectionEnabled: boolean;
  brightnessFactor: number;
  showBrightnessPreview: boolean;
  onMouseDown: (e: React.MouseEvent<HTMLCanvasElement>) => void;
  onMouseMove: (e: React.MouseEvent<HTMLCanvasElement>) => void;
  onMouseUp: () => void;
}

export function ImageCanvas({
  image,
  canvasWidth,
  canvasHeight,
  selections,
  currentSelection,
  selectionEnabled,
  brightnessFactor,
  showBrightnessPreview,
  onMouseDown,
  onMouseMove,
  onMouseUp,
}: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !image) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.clearRect(0, 0, canvasWidth, canvasHeight);
    ctx.drawImage(image, 0, 0, canvasWidth, canvasHeight);

    // Draw committed selections
    ctx.strokeStyle = 'rgba(255, 0, 0, 0.8)';
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 3]);
    for (const sel of selections) {
      ctx.fillStyle = 'rgba(255, 0, 0, 0.15)';
      ctx.fillRect(sel.x, sel.y, sel.width, sel.height);
      ctx.strokeRect(sel.x, sel.y, sel.width, sel.height);
    }

    // Draw current drag selection
    if (currentSelection) {
      ctx.strokeStyle = 'rgba(0, 120, 255, 0.9)';
      ctx.fillStyle = 'rgba(0, 120, 255, 0.15)';
      ctx.setLineDash([4, 4]);
      ctx.fillRect(currentSelection.x, currentSelection.y, currentSelection.width, currentSelection.height);
      ctx.strokeRect(currentSelection.x, currentSelection.y, currentSelection.width, currentSelection.height);
    }

    ctx.setLineDash([]);
  }, [image, canvasWidth, canvasHeight, selections, currentSelection]);

  if (!image) return null;

  return (
    <canvas
      ref={canvasRef}
      width={canvasWidth}
      height={canvasHeight}
      style={{
        cursor: selectionEnabled ? 'crosshair' : 'default',
        maxWidth: '100%',
        filter: showBrightnessPreview ? `brightness(${brightnessFactor})` : undefined,
      }}
      onMouseDown={onMouseDown}
      onMouseMove={onMouseMove}
      onMouseUp={onMouseUp}
      onMouseLeave={onMouseUp}
    />
  );
}
