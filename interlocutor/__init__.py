"""
Interlocutor - A structured chatbot framework for conducting conversations in stages.

This module provides classes for creating multi-stage conversational flows
with different goal types (data collection, confirmation, selection, computation, presentation).
"""

__version__ = "0.1.0"
__author__ = "Your Name"

from .stage import (
    Stage,
    StageStatus,
    CollectDataStage,
    ConfirmationStage,
    SelectionStage,
    ComputationStage,
    PresentationStage,
)
from .session import Session, SessionStatus

# Package-level exports
__all__ = [
    "Stage",
    "StageStatus",
    "CollectDataStage",
    "ConfirmationStage",
    "SelectionStage",
    "ComputationStage",
    "PresentationStage",
    "Session",
    "SessionStatus",
]
