import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from src.artifacts import MODEL_FILENAME, companion_metadata_path, load_artifact


def resolve_path(path_value):
    path = Path(path_value)

    if path.is_absolute():
        return path

    return PROJECT_ROOT / path


def validate_model_features(model, metadata):
    expected_features = getattr(model, "feature_names_in_", None)
    if expected_features is None:
        # El primer paso del pipeline aprobado no expone feature_names_in_.
        preprocessor = getattr(model, "named_steps", {}).get("preprocessor")
        fitted_features = getattr(preprocessor, "feature_names_in_", None)
        if fitted_features is not None:
            derived = set(metadata["engineered_numeric_features"])
            derived.update(metadata["engineered_categorical_features"])
            expected_features = [name for name in fitted_features if name not in derived]
    if expected_features is None or list(expected_features) != metadata["base_features"]:
        raise ValueError("base_features no coincide con las variables del modelo.")


def predict_file(input_path, model_path, output_path, metadata_path=None):
    input_path = resolve_path(input_path)
    output_path = resolve_path(output_path)
    model_path = resolve_path(model_path)
    metadata_path = (
        companion_metadata_path(model_path) if metadata_path is None else resolve_path(metadata_path)
    )
    if output_path.resolve() in {model_path.resolve(), metadata_path.resolve()}:
        raise ValueError("El archivo de salida no puede ser el modelo ni sus metadatos.")

    model, metadata = load_artifact(model_path, metadata_path)
    base_features = metadata["base_features"]
    target_order = metadata["target_order"]
    validate_model_features(model, metadata)
    df = pd.read_csv(input_path)

    missing_columns = [
        column
        for column in base_features
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Faltan columnas requeridas para inferencia: "
            f"{missing_columns}"
        )

    # target_order[i] es la etiqueta del código i. predict_proba usa el orden de classes_.
    class_ids = np.arange(len(target_order))
    classes = np.asarray(getattr(model, "classes_", None))
    if (
        classes.ndim != 1
        or classes.dtype.kind not in "iu"
        or not np.array_equal(np.sort(classes), class_ids)
    ):
        raise ValueError("classes_ no coincide con los códigos de target_order.")

    X = df[base_features].copy()
    predictions_encoded = np.asarray(model.predict(X))
    probabilities = np.asarray(model.predict_proba(X))
    if (
        predictions_encoded.shape != (len(X),)
        or predictions_encoded.dtype.kind not in "iu"
        or not np.isin(predictions_encoded, classes).all()
    ):
        raise ValueError("Las predicciones contienen códigos incompatibles con classes_.")
    if (
        probabilities.shape != (len(X), len(classes))
        or probabilities.dtype.kind not in "fiu"
        or not np.isfinite(probabilities).all()
        or np.any((probabilities < 0) | (probabilities > 1))
        or not np.allclose(probabilities.sum(axis=1), 1, rtol=0, atol=1e-6)
    ):
        raise ValueError("predict_proba devolvió probabilidades incompatibles con classes_.")
    probabilities = probabilities[:, np.argsort(classes)]
    confidence = probabilities.max(axis=1)
    if not np.array_equal(probabilities[np.arange(len(X)), predictions_encoded], confidence):
        raise ValueError("Las predicciones no corresponden a las probabilidades máximas.")
    predictions = [target_order[index] for index in predictions_encoded]

    result = pd.DataFrame()

    if "uid" in df.columns:
        result["uid"] = df["uid"].values

    result["priceRange_prediction"] = predictions
    result["prediction_confidence"] = confidence

    for index, label in enumerate(target_order):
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
        default=f"models/{MODEL_FILENAME}",
        help="Ruta del pipeline entrenado.",
    )
    parser.add_argument(
        "--metadata",
        help="Ruta del JSON; por defecto se busca junto al modelo.",
    )

    args = parser.parse_args()

    predict_file(
        input_path=args.input,
        model_path=args.model,
        output_path=args.output,
        metadata_path=args.metadata,
    )


if __name__ == "__main__":
    main()
