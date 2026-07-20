"""
models/pipeline.py

Machine learning model pipeline.

Author: Milo Norman
"""

from __future__ import annotations

from models.linear import LinearModel
from models.random_forest import RandomForestModel


class ModelPipeline:

    def __init__(self):

        self.models = [

            LinearModel(),

            RandomForestModel(),

        ]

    # --------------------------------------------------

    def train(

        self,

        X,

        y,

    ):

        for model in self.models:

            model.train(

                X,

                y,

            )

    # --------------------------------------------------

    def predict(

        self,

        X,

    ):

        predictions = {}

        for model in self.models:

            predictions[model.name] = model.predict(

                X,

            )

        return predictions

    # --------------------------------------------------

    def score(

        self,

        X,

        y,

    ):

        scores = {}

        for model in self.models:

            scores[model.name] = model.score(

                X,

                y,

            )

        return scores

    # --------------------------------------------------

    def feature_importance(self):

        importance = {}

        for model in self.models:

            value = model.feature_importance()

            if value is not None:

                importance[model.name] = value

        return importance