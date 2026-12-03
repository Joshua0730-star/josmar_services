"""Training module for model definition and training."""

from .model import ImagesModel
from .train import train_model, evaluate_model, set_seed

__all__ = ["ImagesModel", "train_model", "evaluate_model", "set_seed"]