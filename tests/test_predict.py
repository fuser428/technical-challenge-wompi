import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd

from src.predict import predict_file


TARGET_ORDER = ["0-250000", "250000-350000", "350000-450000", "450000-650000", "650000+"]


class TestPredict(unittest.TestCase):

    def setUp(self):
        self.model_path = (
            "models/price_range_xgboost_pipeline.joblib"
        )
        self.metadata = json.loads(
            Path("models/price_range_xgboost_metadata.json").read_text(encoding="utf-8")
        )

        self.data = pd.DataFrame({
            "uid": [1001, 1002],
            "city": ["austin", "austin"],
            "homeType": ["Single Family", "Condo"],
            "latitude": [30.25, 30.35],
            "longitude": [-97.75, -97.80],
            "garageSpaces": [2, 1],
            "hasSpa": [False, True],
            "yearBuilt": [2000, 2010],
            "numOfPatioAndPorchFeatures": [1, 2],
            "lotSizeSqFt": [8000.0, 10000.0],
            "avgSchoolRating": [6.0, 8.0],
            "MedianStudentsPerTeacher": [15, 16],
            "numOfBathrooms": [2.0, 3.0],
            "numOfBedrooms": [3, 4],
        })

    def run_inference(self, data, metadata=None):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.csv"
            output_path = Path(directory) / "output.csv"
            metadata_path = None

            data.to_csv(input_path, index=False)
            if metadata is not None:
                metadata_path = Path(directory) / "custom.json"
                metadata_path.write_text(json.dumps(metadata), encoding="utf-8")

            predict_file(
                input_path=input_path,
                model_path=self.model_path,
                output_path=output_path,
                metadata_path=metadata_path,
            )

            return pd.read_csv(output_path)

    def test_prediction_count(self):
        result = self.run_inference(self.data)

        self.assertEqual(
            len(result),
            len(self.data)
        )

    def test_valid_classes(self):
        result = self.run_inference(self.data)

        self.assertTrue(
            result["priceRange_prediction"]
            .isin(TARGET_ORDER)
            .all()
        )

    def test_probabilities(self):
        result = self.run_inference(self.data)

        probability_columns = [
            f"prob_{label}"
            for label in TARGET_ORDER
        ]

        probabilities = result[probability_columns].to_numpy()

        self.assertEqual(
            probabilities.shape, (2, 5)
        )

        self.assertTrue(
            ((probabilities >= 0) & (probabilities <= 1))
            .all()
        )

        np.testing.assert_allclose(
            probabilities.sum(axis=1),
            np.ones(2),
            atol=1e-6,
        )

        np.testing.assert_allclose(
            result["prediction_confidence"],
            probabilities.max(axis=1),
            atol=1e-6,
        )

        expected_classes = np.array(TARGET_ORDER)[
            probabilities.argmax(axis=1)
        ]

        np.testing.assert_array_equal(
            result["priceRange_prediction"],
            expected_classes,
        )

    def test_uid_preservation(self):
        result = self.run_inference(self.data)

        np.testing.assert_array_equal(
            result["uid"],
            self.data["uid"],
        )

    def test_inference_without_uid(self):
        result = self.run_inference(
            self.data.drop(columns=["uid"])
        )

        self.assertNotIn("uid", result.columns)

    def test_missing_required_columns(self):
        invalid_data = self.data.drop(
            columns=["latitude"]
        )

        with self.assertRaises(ValueError):
            self.run_inference(invalid_data)

    def test_hash_mismatch_is_rejected_before_deserialization(self):
        metadata = {**self.metadata, "artifact_sha256": "0" * 64}
        with patch("src.artifacts.joblib.load") as deserialize:
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                self.run_inference(self.data, metadata)
            deserialize.assert_not_called()

    def test_incompatible_features_are_rejected(self):
        metadata = {**self.metadata, "base_features": self.metadata["base_features"][:-1]}
        with self.assertRaisesRegex(ValueError, "base_features"):
            self.run_inference(self.data, metadata)

    def test_explicit_metadata_path(self):
        expected = self.run_inference(self.data)
        result = self.run_inference(self.data, self.metadata)
        pd.testing.assert_frame_equal(expected, result)

    def test_alternative_target_and_probability_order(self):
        target_order = ["alto", "bajo", "medio"]
        metadata = {**self.metadata, "target_order": target_order}
        probabilities = np.array([[0.8, 0.1, 0.1], [0.05, 0.15, 0.8]])
        model = SimpleNamespace(
            feature_names_in_=metadata["base_features"],
            classes_=np.array([2, 0, 1]),
            predict=lambda _: np.array([2, 1]),
            predict_proba=lambda _: probabilities,
        )
        with patch("src.predict.load_artifact", return_value=(model, metadata)):
            result = self.run_inference(self.data)
        self.assertEqual(result["priceRange_prediction"].tolist(), ["medio", "bajo"])
        self.assertEqual(result.columns[-3:].tolist(), ["prob_alto", "prob_bajo", "prob_medio"])
        np.testing.assert_allclose(result.iloc[:, -3:].to_numpy(), probabilities[:, [1, 2, 0]])

    def test_incompatible_class_codes_are_rejected(self):
        model = SimpleNamespace(
            feature_names_in_=self.metadata["base_features"],
            classes_=np.array([0, 1, 2, 4, 5]),
        )
        with patch("src.predict.load_artifact", return_value=(model, self.metadata)):
            with self.assertRaisesRegex(ValueError, "classes_"):
                self.run_inference(self.data)

    def test_invalid_prediction_outputs_are_rejected(self):
        good_probs = np.tile([0.8, 0.05, 0.05, 0.05, 0.05], (2, 1))
        cases = (
            (np.array([0, -1]), good_probs, "predicciones contienen códigos"),
            (np.array([0, 0]), good_probs[:, :4], "predict_proba"),
            (np.array([0, 1]), good_probs, "probabilidades máximas"),
        )
        for predictions, probabilities, message in cases:
            with self.subTest(message=message):
                model = SimpleNamespace(
                    feature_names_in_=self.metadata["base_features"],
                    classes_=np.arange(5),
                    predict=lambda _: predictions,
                    predict_proba=lambda _: probabilities,
                )
                with patch("src.predict.load_artifact", return_value=(model, self.metadata)):
                    with self.assertRaisesRegex(ValueError, message):
                        self.run_inference(self.data)


if __name__ == "__main__":
    unittest.main()
