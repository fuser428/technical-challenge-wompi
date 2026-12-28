import numpy as np
import pandas as pd

from sklearn.base import BaseEstimator, TransformerMixin


class RealEstateFeatureEngineer(
    BaseEstimator,
    TransformerMixin
):
    """Crea variables inmobiliarias y geográficas."""

    def __init__(self, reference_year=2019):
        self.reference_year = reference_year

    def fit(self, X, y=None):
        X = pd.DataFrame(X).copy()

        self.center_latitude_ = X["latitude"].median()
        self.center_longitude_ = X["longitude"].median()

        return self

    def transform(self, X):
        X = pd.DataFrame(X).copy()

        latitude_centered = (
            X["latitude"] - self.center_latitude_
        )

        longitude_centered = (
            X["longitude"] - self.center_longitude_
        )

        X["latitude_centered"] = latitude_centered
        X["longitude_centered"] = longitude_centered

        latitude_km = latitude_centered * 111.32

        longitude_km = (
            longitude_centered
            * 111.32
            * np.cos(np.radians(self.center_latitude_))
        )

        X["geo_distance_km"] = np.sqrt(
            latitude_km ** 2 + longitude_km ** 2
        )

        north = latitude_centered >= 0
        east = longitude_centered >= 0

        X["geo_quadrant"] = np.select(
            [
                north & east,
                north & ~east,
                ~north & east,
            ],
            [
                "NE",
                "NW",
                "SE",
            ],
            default="SW",
        )

        bedrooms = X["numOfBedrooms"].clip(lower=1)
        bathrooms = X["numOfBathrooms"].clip(lower=1)
        lot_size = X["lotSizeSqFt"].clip(lower=0)

        X["property_age"] = (
            self.reference_year - X["yearBuilt"]
        ).clip(lower=0)

        X["lot_size_log1p"] = np.log1p(lot_size)
        X["lot_per_bedroom"] = lot_size / bedrooms
        X["lot_per_bathroom"] = lot_size / bathrooms
        X["bathrooms_per_bedroom"] = (
            X["numOfBathrooms"] / bedrooms
        )
        X["total_rooms"] = (
            X["numOfBedrooms"] + X["numOfBathrooms"]
        )
        X["garage_per_bedroom"] = (
            X["garageSpaces"] / bedrooms
        )
        X["school_quality_index"] = (
            X["avgSchoolRating"]
            / X["MedianStudentsPerTeacher"].clip(lower=1)
        )
        X["spa_bathroom_interaction"] = (
            X["hasSpa"].fillna(False).astype(int)
            * X["numOfBathrooms"]
        )

        return X
