"""
models/random_forest.py

Random Forest Regression model.

Author: Milo Norman
"""

from __future__ import annotations

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score

from models.base import BaseModel


class RandomForestModel(BaseModel):

    name = "random_forest"

    # --------------------------------------------------

    def __init__(

        self,

        n_estimators=200,

        max_depth=None,

        random_state=42,

    ):

        super().__init__()

        self.model = RandomForestRegressor(

            n_estimators=n_estimators,

            max_depth=max_depth,

            random_state=random_state,

            n_jobs=-1,

        )

    # --------------------------------------------------

    def train(

        self,

        X,

        y,

    ):

        self.model.fit(

            X,

            y,

        )

    # --------------------------------------------------

    def predict(

        self,

        X,

    ):

        return self.model.predict(

            X,

        )

    # --------------------------------------------------

    def score(

        self,

        X,

        y,

    ):

        predictions = self.predict(

            X,

        )

        return r2_score(

            y,

            predictions,

        )

    # --------------------------------------------------

    def feature_importance(self):

        return self.model.feature_importances_