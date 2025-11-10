"""
Stage module for Interlocutor.

Defines the base Stage class and specialized stage types for different conversation goals.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Callable, List
from enum import Enum


class StageStatus(Enum):
    """Status of a stage in the conversation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class Stage(ABC):
    """
    Base class for conversation stages.

    A stage represents a single step in a structured conversation with a specific goal.
    Each stage can interact with the user, validate responses, and produce results.
    """

    def __init__(
        self,
        stage_id: str,
        description: str,
        max_retries: int = 3,
        next_stage_resolver: Optional[Callable[[Dict[str, Any]], str]] = None,
    ):
        """
        Initialize a Stage.

        Args:
            stage_id: Unique identifier for this stage
            description: Human-readable description of the stage's purpose
            max_retries: Maximum number of retry attempts for invalid inputs
            next_stage_resolver: Optional function to determine next stage based on context
                                Returns the next stage_id, or None for sequential flow
        """
        self.stage_id = stage_id
        self.description = description
        self.max_retries = max_retries
        self.next_stage_resolver = next_stage_resolver
        self.status = StageStatus.PENDING
        self.result: Optional[Any] = None
        self.retry_count = 0

    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Any:
        """
        Execute the stage logic.

        Args:
            context: Current conversation context with data from previous stages

        Returns:
            The result of the stage execution
        """
        pass

    @abstractmethod
    def validate(self, user_input: str, context: Dict[str, Any]) -> bool:
        """
        Validate user input for this stage.

        Args:
            user_input: The user's response
            context: Current conversation context

        Returns:
            True if input is valid, False otherwise
        """
        pass

    @abstractmethod
    def get_prompt(self, context: Dict[str, Any]) -> str:
        """
        Generate the prompt for the user.

        Args:
            context: Current conversation context

        Returns:
            The prompt string to display to the user
        """
        pass

    def get_next_stage_id(self, context: Dict[str, Any]) -> Optional[str]:
        """
        Determine the next stage ID based on context.

        Args:
            context: Current conversation context

        Returns:
            The next stage ID, or None for sequential flow
        """
        if self.next_stage_resolver:
            return self.next_stage_resolver(context)
        return None

    def is_complete(self) -> bool:
        """Check if the stage has been completed successfully."""
        return self.status == StageStatus.COMPLETED

    def reset(self):
        """Reset the stage to its initial state."""
        self.status = StageStatus.PENDING
        self.result = None
        self.retry_count = 0


class CollectDataStage(Stage):
    """
    Stage for collecting specific data from the user.

    This stage asks the user for information and validates the response
    against specified criteria (e.g., data type, format, constraints).
    """

    def __init__(
        self,
        stage_id: str,
        description: str,
        prompt_template: str,
        validation_fn: Optional[Callable[[str], bool]] = None,
        expected_type: Optional[type] = None,
        **kwargs
    ):
        """
        Initialize a CollectDataStage.

        Args:
            stage_id: Unique identifier for this stage
            description: Human-readable description
            prompt_template: Template for generating the prompt (can use context variables)
            validation_fn: Optional custom validation function
            expected_type: Expected data type (str, int, float, etc.)
            **kwargs: Additional arguments passed to Stage
        """
        super().__init__(stage_id, description, **kwargs)
        self.prompt_template = prompt_template
        self.validation_fn = validation_fn
        self.expected_type = expected_type

    def execute(self, context: Dict[str, Any]) -> Any:
        """Execute data collection logic with LLM integration."""
        # TODO: Implement with LangChain
        pass

    def validate(self, user_input: str, context: Dict[str, Any]) -> bool:
        """Validate the collected data."""
        if self.validation_fn:
            return self.validation_fn(user_input)
        if self.expected_type:
            try:
                self.expected_type(user_input)
                return True
            except (ValueError, TypeError):
                return False
        return True

    def get_prompt(self, context: Dict[str, Any]) -> str:
        """Generate the data collection prompt."""
        return self.prompt_template.format(**context)


class ConfirmationStage(Stage):
    """
    Stage for confirming a decision (yes/no).

    Asks the user to confirm or reject a proposed action or statement.
    """

    def __init__(
        self,
        stage_id: str,
        description: str,
        prompt_template: str,
        **kwargs
    ):
        """
        Initialize a ConfirmationStage.

        Args:
            stage_id: Unique identifier for this stage
            description: Human-readable description
            prompt_template: Template for the confirmation prompt
            **kwargs: Additional arguments passed to Stage
        """
        super().__init__(stage_id, description, **kwargs)
        self.prompt_template = prompt_template

    def execute(self, context: Dict[str, Any]) -> bool:
        """Execute confirmation logic."""
        # TODO: Implement with LangChain
        pass

    def validate(self, user_input: str, context: Dict[str, Any]) -> bool:
        """Validate that input is a yes/no response."""
        normalized = user_input.lower().strip()
        return normalized in ['yes', 'no', 'y', 'n', 'true', 'false']

    def get_prompt(self, context: Dict[str, Any]) -> str:
        """Generate the confirmation prompt."""
        return self.prompt_template.format(**context)


class SelectionStage(Stage):
    """
    Stage for selecting from multiple alternatives.

    Presents options to the user and collects their choice.
    """

    def __init__(
        self,
        stage_id: str,
        description: str,
        prompt_template: str,
        options: List[str],
        allow_multiple: bool = False,
        **kwargs
    ):
        """
        Initialize a SelectionStage.

        Args:
            stage_id: Unique identifier for this stage
            description: Human-readable description
            prompt_template: Template for the selection prompt
            options: List of available options
            allow_multiple: Whether multiple selections are allowed
            **kwargs: Additional arguments passed to Stage
        """
        super().__init__(stage_id, description, **kwargs)
        self.prompt_template = prompt_template
        self.options = options
        self.allow_multiple = allow_multiple

    def execute(self, context: Dict[str, Any]) -> Any:
        """Execute selection logic."""
        # TODO: Implement with LangChain
        pass

    def validate(self, user_input: str, context: Dict[str, Any]) -> bool:
        """Validate that the selection is valid."""
        if self.allow_multiple:
            selections = [s.strip() for s in user_input.split(',')]
            return all(s in self.options for s in selections)
        return user_input.strip() in self.options

    def get_prompt(self, context: Dict[str, Any]) -> str:
        """Generate the selection prompt with options."""
        options_str = "\n".join(f"- {opt}" for opt in self.options)
        prompt = self.prompt_template.format(**context)
        return f"{prompt}\n\nOptions:\n{options_str}"


class ComputationStage(Stage):
    """
    Stage for performing computation without user interaction.

    Executes a computational task using the current context, potentially
    leveraging LLM capabilities for complex reasoning.
    """

    def __init__(
        self,
        stage_id: str,
        description: str,
        computation_fn: Callable[[Dict[str, Any]], Any],
        **kwargs
    ):
        """
        Initialize a ComputationStage.

        Args:
            stage_id: Unique identifier for this stage
            description: Human-readable description
            computation_fn: Function that performs the computation
            **kwargs: Additional arguments passed to Stage
        """
        super().__init__(stage_id, description, **kwargs)
        self.computation_fn = computation_fn

    def execute(self, context: Dict[str, Any]) -> Any:
        """Execute the computation."""
        self.status = StageStatus.IN_PROGRESS
        try:
            result = self.computation_fn(context)
            self.result = result
            self.status = StageStatus.COMPLETED
            return result
        except Exception as e:
            self.status = StageStatus.FAILED
            raise

    def validate(self, user_input: str, context: Dict[str, Any]) -> bool:
        """Computation stages don't require validation."""
        return True

    def get_prompt(self, context: Dict[str, Any]) -> str:
        """Computation stages don't generate prompts."""
        return ""


class PresentationStage(Stage):
    """
    Stage for presenting data to the user.

    Displays information, results, or summaries to the user without
    requiring input (or with optional acknowledgment).
    """

    def __init__(
        self,
        stage_id: str,
        description: str,
        presentation_template: str,
        require_acknowledgment: bool = False,
        **kwargs
    ):
        """
        Initialize a PresentationStage.

        Args:
            stage_id: Unique identifier for this stage
            description: Human-readable description
            presentation_template: Template for presenting data
            require_acknowledgment: Whether to wait for user acknowledgment
            **kwargs: Additional arguments passed to Stage
        """
        super().__init__(stage_id, description, **kwargs)
        self.presentation_template = presentation_template
        self.require_acknowledgment = require_acknowledgment

    def execute(self, context: Dict[str, Any]) -> str:
        """Execute presentation logic."""
        self.status = StageStatus.IN_PROGRESS
        presentation = self.get_prompt(context)
        self.result = presentation
        if not self.require_acknowledgment:
            self.status = StageStatus.COMPLETED
        return presentation

    def validate(self, user_input: str, context: Dict[str, Any]) -> bool:
        """Validate acknowledgment if required."""
        if not self.require_acknowledgment:
            return True
        return len(user_input.strip()) > 0

    def get_prompt(self, context: Dict[str, Any]) -> str:
        """Generate the presentation content."""
        return self.presentation_template.format(**context)
