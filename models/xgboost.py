"""
models/xgboost.py

XGBoost Regression model.

Author: Milo Norman
"""

from __future__ import annotations

from xgboost import XGBRegressor
from sklearn.metrics import r2_score

from models.base import BaseModel


class XGBoostModel(BaseModel):

    name = "xgboost"

    # --------------------------------------------------

    def __init__(

        self,

        n_estimators=300,

        learning_rate=0.05,

        max_depth=6,

        random_state=42,

    ):

        super().__init__()

        self.model = XGBRegressor(

            n_estimators=n_estimators,

            learning_rate=learning_rate,

            max_depth=max_depth,

            random_state=random_state,

            objective="reg:squarederror",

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