import argparse
import sys
from pathlib import Path

import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


TARGET_ORDER = [
    "0-250000",
    "250000-350000",
    "350000-450000",
    "450000-650000",
    "650000+",
]

MODEL_FEATURES = [
    "city",
    "homeType",
    "latitude",
    "longitude",
    "garageSpaces",
    "hasSpa",
    "yearBuilt",
    "numOfPatioAndPorchFeatures",
    "lotSizeSqFt",
    "avgSchoolRating",
    "MedianStudentsPerTeacher",
    "numOfBathrooms",
    "numOfBedrooms",
]


def resolve_path(path_value):
    path = Path(path_value)

    if path.is_absolute():
        return path

    return PROJECT_ROOT / path


def load_model(model_path):
    return joblib.load(resolve_path(model_path))


def predict_file(input_path, model_path, output_path):
    input_path = resolve_path(input_path)
    output_path = resolve_path(output_path)

    df = pd.read_csv(input_path)

    missing_columns = [
        column
        for column in MODEL_FEATURES
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Faltan columnas requeridas para inferencia: "
            f"{missing_columns}"
        )

    model = load_model(model_path)

    X = df[MODEL_FEATURES].copy()

    predictions_encoded = model.predict(X)
    probabilities = model.predict_proba(X)

    predictions_encoded = predictions_encoded.astype(int)

    predictions = [
        TARGET_ORDER[index]
        for index in predictions_encoded
    ]

    result = pd.DataFrame()

    if "uid" in df.columns:
        result["uid"] = df["uid"].values

    result["priceRange_prediction"] = predictions
    result["prediction_confidence"] = probabilities.max(axis=1)

    for index, label in enumerate(TARGET_ORDER):
        result[f"prob_{label}"] = probabilities[:, index]

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    result.to_csv(output_path, index=False)

    print(f"Registros procesados: {len(result):,}")
    print(f"Archivo generado: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Genera predicciones de priceRange "
            "para un archivo CSV."
        )
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Ruta del archivo CSV de entrada.",
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Ruta del CSV de predicciones.",
    )

    parser.add_argument(
        "--model",
        default=(
            "models/"
            "price_range_xgboost_pipeline.joblib"
        ),
        help="Ruta del pipeline entrenado.",
    )

    args = parser.parse_args()

    predict_file(
        input_path=args.input,
        model_path=args.model,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()
