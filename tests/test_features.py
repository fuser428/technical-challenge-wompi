import unittest

import numpy as np
import pandas as pd

from src.features import RealEstateFeatureEngineer


class TestRealEstateFeatureEngineer(unittest.TestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "latitude": [30.0, 32.0],
            "longitude": [-98.0, -96.0],
            "yearBuilt": [2000, 2010],
            "lotSizeSqFt": [8000.0, 10000.0],
            "numOfBedrooms": [4, 5],
            "numOfBathrooms": [2, 3],
            "garageSpaces": [2, 3],
            "avgSchoolRating": [6.0, 8.0],
            "MedianStudentsPerTeacher": [15, 16],
            "hasSpa": [True, False],
        })

        self.transformer = RealEstateFeatureEngineer(
            reference_year=2019
        )

    def test_geographic_center(self):
        self.transformer.fit(self.data)

        self.assertAlmostEqual(
            self.transformer.center_latitude_, 31.0
        )

        self.assertAlmostEqual(
            self.transformer.center_longitude_, -97.0
        )

    def test_engineered_features(self):
        result = self.transformer.fit_transform(self.data)

        self.assertEqual(
            result.loc[0, "property_age"], 19
        )

        self.assertAlmostEqual(
            result.loc[0, "lot_per_bedroom"], 2000.0
        )

        self.assertAlmostEqual(
            result.loc[0, "bathrooms_per_bedroom"], 0.5
        )

        self.assertEqual(
            result.loc[0, "geo_quadrant"], "SW"
        )

        self.assertEqual(
            result.loc[1, "geo_quadrant"], "NE"
        )

        self.assertTrue(
            np.isfinite(result["geo_distance_km"]).all()
        )

    def test_inference_preserves_training_center(self):
        self.transformer.fit(self.data)

        new_data = self.data.iloc[[0]].copy()
        new_data["latitude"] = 35.0
        new_data["longitude"] = -95.0

        result = self.transformer.transform(new_data)

        self.assertAlmostEqual(
            result["latitude_centered"].iloc[0], 4.0
        )

        self.assertAlmostEqual(
            result["longitude_centered"].iloc[0], 2.0
        )

    def test_zero_denominator(self):
        data = self.data.copy()

        data.loc[0, "numOfBedrooms"] = 0
        data.loc[0, "numOfBathrooms"] = 0
        data.loc[0, "MedianStudentsPerTeacher"] = 0

        result = self.transformer.fit_transform(data)

        ratio_columns = [
            "lot_per_bedroom",
            "lot_per_bathroom",
            "bathrooms_per_bedroom",
            "garage_per_bedroom",
            "school_quality_index",
        ]

        self.assertTrue(
            np.isfinite(
                result[ratio_columns].to_numpy()
            ).all()
        )

    def test_original_data_is_not_modified(self):
        original = self.data.copy(deep=True)

        self.transformer.fit_transform(self.data)

        pd.testing.assert_frame_equal(
            self.data,
            original,
        )


if __name__ == "__main__":
    unittest.main()