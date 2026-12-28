import argparse
import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    log_loss,
    mean_absolute_error,
    cohen_kappa_score,
)

from xgboost import XGBClassifier
from src.features import RealEstateFeatureEngineer


PROJECT_ROOT = Path(__file__).resolve().parents[1]

NUMERIC_FEATURES = [
    "latitude",
    "longitude",
    "garageSpaces",
    "yearBuilt",
    "numOfPatioAndPorchFeatures",
    "lotSizeSqFt",
    "avgSchoolRating",
    "MedianStudentsPerTeacher",
    "numOfBathrooms",
    "numOfBedrooms",
]

CATEGORICAL_FEATURES = [
    "city",
    "homeType",
    "hasSpa",
]

BASE_FEATURES = [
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

ENGINEERED_NUMERIC_FEATURES = [
    "latitude_centered",
    "longitude_centered",
    "geo_distance_km",
    "property_age",
    "lot_size_log1p",
    "lot_per_bedroom",
    "lot_per_bathroom",
    "bathrooms_per_bedroom",
    "total_rooms",
    "garage_per_bedroom",
    "school_quality_index",
    "spa_bathroom_interaction",
]

ENGINEERED_CATEGORICAL_FEATURES = [
    "geo_quadrant",
]


def resolve_path(path_value):
    """Resuelve rutas relativas respecto al repositorio."""
    path = Path(path_value)

    if path.is_absolute():
        return path

    return PROJECT_ROOT / path


def load_config(config_path):
    """Carga la configuración del entrenamiento."""
    with open(
        resolve_path(config_path),
        encoding="utf-8",
    ) as file:
        return json.load(file)


def validate_dataset(df, config):
    """Valida las columnas y clases requeridas."""
    target = config["target"]

    required_columns = BASE_FEATURES + [target]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Columnas faltantes: {missing_columns}"
        )

    if df[target].isna().any():
        raise ValueError(
            "La variable objetivo contiene valores faltantes."
        )

    observed_classes = set(df[target].unique())
    expected_classes = set(config["target_order"])

    if observed_classes != expected_classes:
        raise ValueError(
            "Las clases observadas no coinciden "
            "con las clases esperadas."
        )


def build_pipeline(config):
    """Construye el pipeline de entrenamiento."""

    numeric_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_transformer = Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="most_frequent"),
        ),
        (
            "onehot",
            OneHotEncoder(
                handle_unknown="ignore",
                min_frequency=0.01,
            ),
        ),
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                numeric_transformer,
                NUMERIC_FEATURES
                + ENGINEERED_NUMERIC_FEATURES,
            ),
            (
                "categorical",
                categorical_transformer,
                CATEGORICAL_FEATURES
                + ENGINEERED_CATEGORICAL_FEATURES,
            ),
        ],
        remainder="drop",
    )

    return Pipeline([
        (
            "feature_engineering",
            RealEstateFeatureEngineer(
                reference_year=config["reference_year"]
            ),
        ),
        ("preprocessor", preprocessor),
        (
            "model",
            XGBClassifier(**config["model_params"]),
        ),
    ])


def evaluate_model(pipeline, X_test, y_test, n_classes):
    """Calcula las métricas de clasificación y error ordinal."""

    predictions = pipeline.predict(X_test)
    probabilities = pipeline.predict_proba(X_test)

    return {
        "accuracy": accuracy_score(
            y_test, predictions
        ),
        "balanced_accuracy": balanced_accuracy_score(
            y_test, predictions
        ),
        "macro_f1": f1_score(
            y_test,
            predictions,
            average="macro",
        ),
        "log_loss": log_loss(
            y_test,
            probabilities,
            labels=list(range(n_classes)),
        ),
        "ordinal_mae": mean_absolute_error(
            y_test, predictions
        ),
        "quadratic_weighted_kappa": cohen_kappa_score(
            y_test,
            predictions,
            weights="quadratic",
        ),
    }


def train(input_path, config_path, output_dir):
    """Ejecuta el entrenamiento de extremo a extremo."""

    config = load_config(config_path)

    df = pd.read_csv(resolve_path(input_path))

    validate_dataset(df, config)

    target = config["target"]
    target_order = config["target_order"]

    target_mapping = {
        label: position
        for position, label in enumerate(target_order)
    }

    X = df[BASE_FEATURES].copy()
    y = df[target].copy()

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=config["test_size"],
        stratify=y,
        random_state=config["random_state"],
    )

    y_train = y_train.map(target_mapping)
    y_test = y_test.map(target_mapping)

    print(f"Registros de entrenamiento: {len(X_train):,}")
    print(f"Registros de prueba: {len(X_test):,}")

    pipeline = build_pipeline(config)

    pipeline.fit(X_train, y_train)

    metrics = evaluate_model(
        pipeline,
        X_test,
        y_test,
        len(target_order),
    )

    print("\nMétricas de evaluación:")

    for metric, value in metrics.items():
        print(f"{metric}: {value:.4f}")

    output_dir = resolve_path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    model_path = (
        output_dir / "price_range_xgboost_pipeline.joblib"
    )

    metadata_path = (
        output_dir / "price_range_xgboost_metadata.json"
    )

    if model_path.exists() or metadata_path.exists():
        raise FileExistsError(
            "Ya existen artefactos en el directorio de salida. "
            "Selecciona otro directorio."
        )

    metadata = {
        "model_name": (
            "XGBoost with feature engineering and Optuna"
        ),
        "target": target,
        "target_order": target_order,
        "base_features": BASE_FEATURES,
        "excluded_features": config["excluded_features"],
        "engineered_numeric_features": (
            ENGINEERED_NUMERIC_FEATURES
        ),
        "engineered_categorical_features": (
            ENGINEERED_CATEGORICAL_FEATURES
        ),
        "random_state": config["random_state"],
        "reference_year": config["reference_year"],
        "test_size": config["test_size"],
        "training_records": len(X_train),
        "test_records": len(X_test),
        "selection_metric": "f1_macro",
        "model_params": config["model_params"],
        "test_metrics": {
            metric: float(value)
            for metric, value in metrics.items()
        },
    }

    joblib.dump(pipeline, model_path)

    with open(
        metadata_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False,
        )

    print(f"\nModelo guardado en: {model_path}")
    print(f"Metadatos guardados en: {metadata_path}")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Entrena el modelo de clasificación "
            "de rangos de precio."
        )
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Ruta del dataset de entrenamiento.",
    )

    parser.add_argument(
        "--config",
        default="configs/model_config.json",
        help="Ruta de configuración.",
    )

    parser.add_argument(
        "--output-dir",
        required=True,
        help="Directorio de salida de los artefactos.",
    )

    args = parser.parse_args()

    train(
        input_path=args.input,
        config_path=args.config,
        output_dir=args.output_dir,
    )


if __name__ == "__main__":
    main()