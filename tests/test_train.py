import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd

from src.artifacts import METADATA_FILENAME, MODEL_FILENAME, export_artifacts, model_sha256
from src.train import (
    BASE_FEATURES,
    build_pipeline,
    load_config,
    validate_dataset,
    train,
)


class TestTrain(unittest.TestCase):

    def setUp(self):
        self.config = load_config(
            "configs/model_config.json"
        )

        self.data = pd.DataFrame([
            {
                "uid": i,
                "city": "austin",
                "homeType": "Single Family",
                "latitude": 30.25 + i * 0.001,
                "longitude": -97.75 - i * 0.001,
                "garageSpaces": i % 3,
                "hasSpa": bool(i % 2),
                "yearBuilt": 1980 + i % 40,
                "numOfPatioAndPorchFeatures": i % 4,
                "lotSizeSqFt": 5000.0 + i * 200,
                "avgSchoolRating": 3.0 + i % 6,
                "MedianStudentsPerTeacher": 12 + i % 7,
                "numOfBathrooms": 2.0 + i % 3,
                "numOfBedrooms": 2 + i % 4,
                "priceRange": self.config["target_order"][i % 5],
            }
            for i in range(50)
        ])

    def test_config(self):
        self.assertEqual(
            self.config["target"], "priceRange"
        )

        self.assertEqual(
            len(self.config["target_order"]), 5
        )

        self.assertEqual(
            self.config["model_params"]["objective"],
            "multi:softprob",
        )

    def test_pipeline_structure(self):
        pipeline = build_pipeline(self.config)

        self.assertEqual(
            list(pipeline.named_steps.keys()),
            [
                "feature_engineering",
                "preprocessor",
                "model",
            ],
        )

        model_params = (
            pipeline.named_steps["model"].get_params()
        )

        self.assertEqual(
            model_params["n_estimators"],
            self.config["model_params"]["n_estimators"],
        )

    def test_valid_dataset(self):
        validate_dataset(self.data, self.config)

    def test_missing_columns(self):
        invalid_data = self.data.drop(
            columns=["longitude"]
        )

        with self.assertRaises(ValueError):
            validate_dataset(
                invalid_data, self.config
            )

    def test_invalid_target(self):
        invalid_data = self.data.copy()

        invalid_data.loc[0, "priceRange"] = "invalid"

        with self.assertRaises(ValueError):
            validate_dataset(
                invalid_data, self.config
            )

    def test_training_end_to_end(self):

        config = copy.deepcopy(self.config)

        # Configuración reducida para la prueba.
        config["model_params"]["n_estimators"] = 5
        config["model_params"]["max_depth"] = 2
        config["model_params"]["n_jobs"] = 1

        with tempfile.TemporaryDirectory() as directory:

            directory = Path(directory)

            input_path = directory / "train.csv"
            config_path = directory / "config.json"
            output_dir = directory / "models"

            self.data.to_csv(input_path, index=False)

            with open(
                config_path,
                "w",
                encoding="utf-8",
            ) as file:
                json.dump(config, file)

            train(
                input_path=input_path,
                config_path=config_path,
                output_dir=output_dir,
            )

            model_path = (
                output_dir
                / "price_range_xgboost_pipeline.joblib"
            )

            metadata_path = (
                output_dir
                / "price_range_xgboost_metadata.json"
            )

            self.assertTrue(model_path.exists())
            self.assertTrue(metadata_path.exists())

            pipeline = joblib.load(model_path)

            probabilities = pipeline.predict_proba(
                self.data[BASE_FEATURES]
            )

            self.assertEqual(
                probabilities.shape, (50, 5)
            )

            np.testing.assert_allclose(
                probabilities.sum(axis=1),
                np.ones(50),
                atol=1e-6,
            )

            with open(
                metadata_path,
                encoding="utf-8",
            ) as file:
                metadata = json.load(file)

            self.assertEqual(
                metadata["training_records"], 40
            )

            self.assertEqual(
                metadata["test_records"], 10
            )

            self.assertEqual(metadata["schema_version"], 1)
            self.assertEqual(metadata["artifact_sha256"], model_sha256(model_path))
            self.assertEqual(metadata["environment"]["source"], "export_runtime")
            self.assertIn("xgboost", metadata["environment"]["dependencies"])
            self.assertIsNone(metadata["cross_validation_f1_macro"])

    def test_export_protects_existing_model_or_metadata(self):
        for filename in (MODEL_FILENAME, METADATA_FILENAME):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as directory:
                output_dir = Path(directory)
                existing = output_dir / filename
                existing.write_bytes(b"preexisting")
                with self.assertRaises(FileExistsError):
                    export_artifacts(object(), output_dir, {})
                self.assertEqual(existing.read_bytes(), b"preexisting")
                self.assertEqual(list(output_dir.iterdir()), [existing])

    def test_export_rolls_back_if_metadata_destination_appears(self):
        hardlink_to = Path.hardlink_to

        def publish(path, staged):
            if path.name == METADATA_FILENAME:
                path.write_bytes(b"other writer")
            return hardlink_to(path, staged)

        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            with patch.object(Path, "hardlink_to", publish):
                with self.assertRaises(FileExistsError):
                    export_artifacts(object(), output_dir, {})
            self.assertFalse((output_dir / MODEL_FILENAME).exists())
            self.assertEqual((output_dir / METADATA_FILENAME).read_bytes(), b"other writer")

    def test_training_rejects_existing_model_before_reading_input(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            model_path = output_dir / MODEL_FILENAME
            model_path.write_bytes(b"preexisting")
            with self.assertRaises(FileExistsError):
                train(output_dir / "missing.csv", "configs/model_config.json", output_dir)
            self.assertEqual(model_path.read_bytes(), b"preexisting")


if __name__ == "__main__":
    unittest.main()
