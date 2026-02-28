import type { Selection, UploadResponse } from '../types';
import client from './client';

export async function uploadImage(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await client.post<UploadResponse>('/images/upload', formData);
  return data;
}

export function getImageUrl(imageId: string): string {
  return `/api/images/${imageId}`;
}

export function getProcessedImageUrl(imageId: string): string {
  return `/api/images/processed/${imageId}`;
}

export async function inpaintImage(
  imageId: string,
  selections: Selection[],
  inpaintRadius: number = 5,
  algorithm: string = 'telea'
): Promise<UploadResponse> {
  const { data } = await client.post<UploadResponse>(`/inpaint/${imageId}`, {
    selections,
    inpaint_radius: inpaintRadius,
    algorithm,
  });
  return data;
}

export async function adjustBrightness(
  imageId: string,
  factor: number
): Promise<UploadResponse> {
  const { data } = await client.post<UploadResponse>(`/brightness/${imageId}`, {
    factor,
  });
  return data;
}
