interface Props {
  value: number;
  onChange: (value: number) => void;
  onChangeEnd: (value: number) => void;
  disabled: boolean;
}

// Maps slider position (0~100) to brightness factor (0.2~3.0)
// 50 = 1.0 (original), 0 = 0.2, 100 = 3.0
function sliderToFactor(pos: number): number {
  if (pos <= 50) {
    // 0→0.2, 50→1.0  (linear)
    return 0.2 + (pos / 50) * 0.8;
  }
  // 50→1.0, 100→3.0  (linear)
  return 1.0 + ((pos - 50) / 50) * 2.0;
}

function factorToSlider(factor: number): number {
  if (factor <= 1.0) {
    return ((factor - 0.2) / 0.8) * 50;
  }
  return 50 + ((factor - 1.0) / 2.0) * 50;
}

export function BrightnessSlider({ value, onChange, onChangeEnd, disabled }: Props) {
  const sliderPos = factorToSlider(value);

  const handleChange = (pos: number) => {
    onChange(sliderToFactor(pos));
  };

  const handleEnd = (pos: number) => {
    onChangeEnd(sliderToFactor(pos));
  };

  return (
    <div className="brightness-slider">
      <label>
        밝기: <strong>{value.toFixed(2)}</strong>
      </label>
      <input
        type="range"
        min="0"
        max="100"
        step="1"
        value={sliderPos}
        disabled={disabled}
        onChange={(e) => handleChange(parseFloat(e.target.value))}
        onMouseUp={(e) => handleEnd(parseFloat((e.target as HTMLInputElement).value))}
        onTouchEnd={(e) => handleEnd(parseFloat((e.target as HTMLInputElement).value))}
      />
      <div className="slider-labels">
        <span>어둡게</span>
        <span>원본</span>
        <span>밝게</span>
      </div>
    </div>
  );
}
