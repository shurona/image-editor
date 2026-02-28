interface Props {
  originalUrl: string;
  processedUrl: string;
}

export function ImagePreview({ originalUrl, processedUrl }: Props) {
  return (
    <div className="preview-container">
      <div className="preview-panel">
        <h3>원본</h3>
        <img src={originalUrl} alt="Original" />
      </div>
      <div className="preview-panel">
        <h3>처리 결과</h3>
        <img src={processedUrl} alt="Processed" />
      </div>
    </div>
  );
}
