"""
Session module for Interlocutor.

Defines the Session class that manages the overall conversation flow.
"""

from typing import Dict, Any, Optional, List
from enum import Enum

from .stage import Stage, StageStatus


class SessionStatus(Enum):
    """Status of the conversation session."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABORTED = "aborted"


class Session:
    """
    Manages a structured conversation flow through multiple stages.

    The Session orchestrates the execution of stages, maintains conversation context,
    handles state transitions, and integrates with LangChain for conversation memory.
    """

    def __init__(
        self,
        session_id: str,
        description: str = "",
        initial_context: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize a Session.

        Args:
            session_id: Unique identifier for this session
            description: Human-readable description of the session's purpose
            initial_context: Optional initial context data
        """
        self.session_id = session_id
        self.description = description
        self.stages: Dict[str, Stage] = {}
        self.stage_order: List[str] = []
        self.current_stage_id: Optional[str] = None
        self.context: Dict[str, Any] = initial_context or {}
        self.status = SessionStatus.NOT_STARTED
        self.conversation_history: List[Dict[str, str]] = []

        # LangChain integration
        self.conversation_memory = None  # TODO: Initialize ConversationBufferMemory
        self.llm = None  # TODO: Initialize LLM (e.g., ChatOpenAI)

    def add_stage(self, stage: Stage, position: Optional[int] = None) -> "Session":
        """
        Add a stage to the session.

        Args:
            stage: The stage to add
            position: Optional position in the stage order (None = append)

        Returns:
            Self for method chaining
        """
        if stage.stage_id in self.stages:
            raise ValueError(f"Stage with ID '{stage.stage_id}' already exists")

        self.stages[stage.stage_id] = stage

        if position is None:
            self.stage_order.append(stage.stage_id)
        else:
            self.stage_order.insert(position, stage.stage_id)

        return self

    def remove_stage(self, stage_id: str) -> "Session":
        """
        Remove a stage from the session.

        Args:
            stage_id: ID of the stage to remove

        Returns:
            Self for method chaining
        """
        if stage_id not in self.stages:
            raise ValueError(f"Stage with ID '{stage_id}' does not exist")

        del self.stages[stage_id]
        self.stage_order.remove(stage_id)

        return self

    def start(self) -> str:
        """
        Start the conversation session.

        Returns:
            The initial prompt from the first stage
        """
        if not self.stage_order:
            raise RuntimeError("Cannot start session: no stages defined")

        self.status = SessionStatus.IN_PROGRESS
        self.current_stage_id = self.stage_order[0]
        current_stage = self.stages[self.current_stage_id]
        current_stage.status = StageStatus.IN_PROGRESS

        return current_stage.get_prompt(self.context)

    def process_input(self, user_input: str) -> Dict[str, Any]:
        """
        Process user input for the current stage.

        Args:
            user_input: The user's response

        Returns:
            Dictionary containing:
                - success: Whether the input was valid
                - message: Response message or error
                - complete: Whether the stage is complete
                - session_complete: Whether the entire session is complete
        """
        if self.status != SessionStatus.IN_PROGRESS:
            raise RuntimeError("Session is not in progress")

        if not self.current_stage_id:
            raise RuntimeError("No current stage")

        current_stage = self.stages[self.current_stage_id]

        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_input,
            "stage_id": self.current_stage_id,
        })

        # Validate input
        if not current_stage.validate(user_input, self.context):
            current_stage.retry_count += 1

            if current_stage.retry_count >= current_stage.max_retries:
                current_stage.status = StageStatus.FAILED
                self.status = SessionStatus.ABORTED
                return {
                    "success": False,
                    "message": f"Max retries exceeded for stage '{current_stage.description}'",
                    "complete": False,
                    "session_complete": False,
                }

            return {
                "success": False,
                "message": "Invalid input. Please try again.",
                "complete": False,
                "session_complete": False,
            }

        # Execute the stage with valid input
        try:
            result = current_stage.execute(self.context)
            current_stage.result = result
            current_stage.status = StageStatus.COMPLETED

            # Store result in context
            self.context[current_stage.stage_id] = result

            # Add to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": f"Completed: {current_stage.description}",
                "stage_id": self.current_stage_id,
            })

            # Move to next stage
            next_stage_prompt = self.next_stage()

            return {
                "success": True,
                "message": next_stage_prompt,
                "complete": True,
                "session_complete": self.is_complete(),
            }

        except Exception as e:
            current_stage.status = StageStatus.FAILED
            self.status = SessionStatus.ABORTED
            return {
                "success": False,
                "message": f"Error executing stage: {str(e)}",
                "complete": False,
                "session_complete": False,
            }

    def next_stage(self) -> Optional[str]:
        """
        Move to the next stage in the conversation.

        Returns:
            The prompt for the next stage, or None if session is complete
        """
        if not self.current_stage_id:
            return None

        current_stage = self.stages[self.current_stage_id]

        # Check for custom next stage resolution
        next_stage_id = current_stage.get_next_stage_id(self.context)

        if next_stage_id:
            # Custom branching
            if next_stage_id not in self.stages:
                raise ValueError(f"Next stage ID '{next_stage_id}' not found")
            self.current_stage_id = next_stage_id
        else:
            # Sequential flow
            current_index = self.stage_order.index(self.current_stage_id)
            if current_index + 1 >= len(self.stage_order):
                # No more stages
                self.status = SessionStatus.COMPLETED
                self.current_stage_id = None
                return None

            self.current_stage_id = self.stage_order[current_index + 1]

        # Start the next stage
        next_stage = self.stages[self.current_stage_id]
        next_stage.status = StageStatus.IN_PROGRESS

        return next_stage.get_prompt(self.context)

    def get_current_stage(self) -> Optional[Stage]:
        """
        Get the current stage.

        Returns:
            The current Stage object, or None if no current stage
        """
        if not self.current_stage_id:
            return None
        return self.stages.get(self.current_stage_id)

    def get_context(self) -> Dict[str, Any]:
        """
        Get the current conversation context.

        Returns:
            Dictionary containing all context data
        """
        return self.context.copy()

    def update_context(self, updates: Dict[str, Any]) -> "Session":
        """
        Update the conversation context.

        Args:
            updates: Dictionary of updates to merge into context

        Returns:
            Self for method chaining
        """
        self.context.update(updates)
        return self

    def is_complete(self) -> bool:
        """
        Check if the session has been completed.

        Returns:
            True if all stages are complete, False otherwise
        """
        return self.status == SessionStatus.COMPLETED

    def abort(self, reason: str = "") -> None:
        """
        Abort the session.

        Args:
            reason: Optional reason for aborting
        """
        self.status = SessionStatus.ABORTED
        if reason:
            self.context["abort_reason"] = reason

    def reset(self) -> None:
        """Reset the session to its initial state."""
        self.status = SessionStatus.NOT_STARTED
        self.current_stage_id = None
        self.context.clear()
        self.conversation_history.clear()

        for stage in self.stages.values():
            stage.reset()

    def get_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the session state.

        Returns:
            Dictionary containing session summary information
        """
        return {
            "session_id": self.session_id,
            "description": self.description,
            "status": self.status.value,
            "current_stage": self.current_stage_id,
            "total_stages": len(self.stage_order),
            "completed_stages": sum(
                1 for s in self.stages.values()
                if s.status == StageStatus.COMPLETED
            ),
            "context_keys": list(self.context.keys()),
            "conversation_length": len(self.conversation_history),
        }
