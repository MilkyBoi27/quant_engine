"""
models/base.py

Base class for all machine learning models.

Author: Milo Norman
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseModel(ABC):

    name = "base"

    def __init__(self):

        self.model = None

    # --------------------------------------------------

    @abstractmethod
    def train(

        self,

        X,

        y,

    ):

        """
        Train the model.

        Parameters
        ----------
        X : Feature matrix

        y : Target values
        """

        ...

    # --------------------------------------------------

    @abstractmethod
    def predict(

        self,

        X,

    ):

        """
        Predict using trained model.
        """

        ...

    # --------------------------------------------------

    @abstractmethod
    def score(

        self,

        X,

        y,

    ):

        """
        Return model performance.
        """

        ...

    # --------------------------------------------------

    def feature_importance(self):

        """
        Return feature importance if supported.
        """

        return None