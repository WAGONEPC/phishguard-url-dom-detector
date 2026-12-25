"""CLI inferensi sederhana untuk mendeteksi situs phishing dari URL dan/atau HTML."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd

from src.features import extract_html_features, extract_url_features

DEFAULT_MODEL_PATH = Path("src/models/artifacts/best_model.joblib")


def predict_from_input(
    url: str,
    html: str = "",
    model_path: Path = DEFAULT_MODEL_PATH,
    threshold: float = 0.5,
) -> dict[str, object]:
    bundle = joblib.load(model_path)
    model = bundle["model"]
    feature_cols: list[str] = bundle["features"]

    extracted = extract_url_features(url)
    if html:
        extracted.update(extract_html_features(html, url))

    # Default fitur yang belum diekstrak secara langsung = 1 (netral/sah)
    row = {col: extracted.get(col, 1) for col in feature_cols}
    X_input = pd.DataFrame([row])[feature_cols]
    prob = float(model.predict_proba(X_input)[0, 1])

    is_phishing = prob >= threshold
    risk = "TINGGI" if prob >= 0.75 else ("SEDANG" if prob >= 0.40 else "RENDAH")
    return {
        "url": url,
        "status": "PHISHING" if is_phishing else "LEGITIMATE",
        "probabilitas_phishing": round(prob * 100, 2),
        "level_risiko": risk,
        "model": bundle["name"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Deteksi situs phishing dari URL/HTML.")
    parser.add_argument("--url", required=True, help="URL target yang akan diperiksa")
    parser.add_argument("--html-file", help="Path opsional ke file HTML halaman web")
    parser.add_argument("--model", default=str(DEFAULT_MODEL_PATH), help="Path model joblib")
    parser.add_argument("--threshold", type=float, default=0.5, help="Threshold klasifikasi phishing")
    args = parser.parse_args()

    html_content = Path(args.html_file).read_text(encoding="utf-8", errors="ignore") if args.html_file else ""
    result = predict_from_input(
        url=args.url,
        html=html_content,
        model_path=Path(args.model),
        threshold=args.threshold,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
