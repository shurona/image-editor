import { useCallback, useEffect, useRef, useState } from 'react';

interface ImageLoaderResult {
  image: HTMLImageElement | null;
  scaleFactor: number;
  canvasWidth: number;
  canvasHeight: number;
  loading: boolean;
}

const MAX_CANVAS_WIDTH = 800;

export function useImageLoader(imageUrl: string | null): ImageLoaderResult {
  const [state, setState] = useState<ImageLoaderResult>({
    image: null,
    scaleFactor: 1,
    canvasWidth: 0,
    canvasHeight: 0,
    loading: false,
  });
  const urlRef = useRef(imageUrl);

  const loadImage = useCallback((url: string) => {
    setState(prev => ({ ...prev, loading: true }));
    const img = new Image();
    img.onload = () => {
      if (urlRef.current !== url) return;
      const scale = img.naturalWidth > MAX_CANVAS_WIDTH
        ? img.naturalWidth / MAX_CANVAS_WIDTH
        : 1;
      setState({
        image: img,
        scaleFactor: scale,
        canvasWidth: Math.round(img.naturalWidth / scale),
        canvasHeight: Math.round(img.naturalHeight / scale),
        loading: false,
      });
    };
    img.onerror = () => {
      setState(prev => ({ ...prev, loading: false }));
    };
    img.src = url;
  }, []);

  useEffect(() => {
    urlRef.current = imageUrl;
    if (imageUrl) {
      loadImage(imageUrl);
    } else {
      setState({ image: null, scaleFactor: 1, canvasWidth: 0, canvasHeight: 0, loading: false });
    }
  }, [imageUrl, loadImage]);

  return state;
}
