"""
models/linear.py

Linear Regression model.

Author: Milo Norman
"""

from __future__ import annotations

from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

from models.base import BaseModel


class LinearModel(BaseModel):

    name = "linear"

    # --------------------------------------------------

    def __init__(self):

        super().__init__()

        self.model = LinearRegression()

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

    def coefficients(self):

        return self.model.coef_

    # --------------------------------------------------

    def intercept(self):

        return self.model.intercept_