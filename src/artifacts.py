"""Contrato y persistencia del pipeline de rangos de precio."""

import hashlib
import json
import math
import platform
import re
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib


SCHEMA_VERSION = 1
MODEL_FILENAME = "price_range_xgboost_pipeline.joblib"
METADATA_FILENAME = "price_range_xgboost_metadata.json"
DEPENDENCIES = ("pandas", "numpy", "scipy", "scikit-learn", "xgboost", "joblib", "optuna")


def runtime_versions():
    return {
        "python": platform.python_version(),
        "dependencies": {name: version(name) for name in DEPENDENCIES},
    }


def model_sha256(path):
    with Path(path).open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def companion_metadata_path(model_path):
    stem = model_path.stem.removesuffix("_pipeline")
    return model_path.with_name(f"{stem}_metadata.json")


def build_metadata(
    pipeline, *, target, target_order, base_features, excluded_features,
    engineered_numeric_features, engineered_categorical_features, random_state,
    reference_year, test_size, training_records, test_records, test_metrics,
    optuna_history=None,
):
    """Construye los campos comunes a ambas rutas de entrenamiento."""
    model_params = {}
    for key, value in pipeline.named_steps["model"].get_params(deep=False).items():
        if hasattr(value, "item"):
            value = value.item()
        if value is not None and not (isinstance(value, float) and not math.isfinite(value)):
            model_params[key] = value

    history = optuna_history or {}
    best_params = history.get("best_params")
    if best_params is not None and any(model_params.get(k) != v for k, v in best_params.items()):
        history = {}
        best_params = None

    return {
        "model_name": "XGBoost with feature engineering" + (" and Optuna" if history else ""),
        "target": target,
        "target_order": list(target_order),
        "excluded_features": list(excluded_features),
        "base_features": list(base_features),
        "engineered_numeric_features": list(engineered_numeric_features),
        "engineered_categorical_features": list(engineered_categorical_features),
        "random_state": random_state,
        "reference_year": reference_year,
        "test_size": test_size,
        "training_records": training_records,
        "test_records": test_records,
        "selection_metric": history.get("selection_metric"),
        "optuna_n_trials": history.get("optuna_n_trials"),
        "cross_validation_f1_macro": history.get("cross_validation_f1_macro"),
        "best_params": best_params,
        "model_params": model_params,
        "test_metrics": {key: float(value) for key, value in test_metrics.items()},
    }


def ensure_export_available(output_dir):
    output_dir = Path(output_dir)
    model_path = output_dir / MODEL_FILENAME
    metadata_path = output_dir / METADATA_FILENAME
    for path in (model_path, metadata_path):
        if path.exists() or path.is_symlink():
            raise FileExistsError(f"Ya existe un artefacto en {path}. Elige otro directorio.")
    return model_path, metadata_path


def export_artifacts(pipeline, output_dir, metadata):
    """Prepara ambos archivos y los publica sin reemplazar destinos existentes."""
    model_path, metadata_path = ensure_export_available(output_dir)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=model_path.parent) as staging_dir:
        staged_model = Path(staging_dir) / MODEL_FILENAME
        staged_metadata = Path(staging_dir) / METADATA_FILENAME
        joblib.dump(pipeline, staged_model)
        payload = {
            **metadata,
            "schema_version": SCHEMA_VERSION,
            "environment": {**runtime_versions(), "source": "export_runtime"},
            "artifact_sha256": model_sha256(staged_model),
        }
        staged_metadata.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        # Los enlaces fallan si el destino apareció después de la comprobación.
        model_path.hardlink_to(staged_model)
        try:
            metadata_path.hardlink_to(staged_metadata)
        except OSError:
            model_path.unlink()
            raise

    return model_path, metadata_path


def load_artifact(model_path, metadata_path):
    """Comprueba el contrato y el hash antes de cargar un pipeline de confianza."""
    metadata = json.loads(Path(metadata_path).read_text(encoding="utf-8"))
    if not isinstance(metadata, dict) or type(metadata.get("schema_version")) is not int:
        raise ValueError("Los metadatos deben indicar una versión de esquema entera.")
    if metadata["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"Versión de esquema incompatible: {metadata['schema_version']}.")

    required_nonempty = ("target_order", "base_features")
    for field in (*required_nonempty, "engineered_numeric_features", "engineered_categorical_features"):
        values = metadata.get(field)
        if (
            not isinstance(values, list) or (field in required_nonempty and not values)
            or not all(isinstance(value, str) and value.strip() for value in values)
            or len(set(values)) != len(values)
        ):
            raise ValueError(f"Metadatos incompatibles: {field} debe contener nombres únicos.")

    expected = metadata.get("artifact_sha256")
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("Los metadatos deben incluir artifact_sha256 en formato hexadecimal.")

    with Path(model_path).open("rb") as file:
        actual = hashlib.file_digest(file, "sha256").hexdigest()
        if actual != expected:
            raise ValueError("El SHA-256 del modelo no coincide con los metadatos.")
        file.seek(0)
        return joblib.load(file), metadata
