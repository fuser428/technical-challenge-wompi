import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.predict import predict_file, TARGET_ORDER


class TestPredict(unittest.TestCase):

    def setUp(self):
        self.model_path = (
            "models/price_range_xgboost_pipeline.joblib"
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

    def run_inference(self, data):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.csv"
            output_path = Path(directory) / "output.csv"

            data.to_csv(input_path, index=False)

            predict_file(
                input_path=input_path,
                model_path=self.model_path,
                output_path=output_path,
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


if __name__ == "__main__":
    unittest.main()