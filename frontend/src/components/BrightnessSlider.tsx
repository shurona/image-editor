interface Props {
  value: number;
  onChange: (value: number) => void;
  onChangeEnd: (value: number) => void;
  disabled: boolean;
}

export function BrightnessSlider({ value, onChange, onChangeEnd, disabled }: Props) {
  return (
    <div className="brightness-slider">
      <label>
        밝기: <strong>{value.toFixed(2)}</strong>
      </label>
      <input
        type="range"
        min="0.2"
        max="3.0"
        step="0.05"
        value={value}
        disabled={disabled}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        onMouseUp={(e) => onChangeEnd(parseFloat((e.target as HTMLInputElement).value))}
        onTouchEnd={(e) => onChangeEnd(parseFloat((e.target as HTMLInputElement).value))}
      />
      <div className="slider-labels">
        <span>어둡게</span>
        <span>원본</span>
        <span>밝게</span>
      </div>
    </div>
  );
}
