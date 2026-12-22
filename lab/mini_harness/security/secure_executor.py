"""Secure tool executor integrating all security layers."""

import hashlib
import inspect
import json
from dataclasses import dataclass
from typing import Any, Awaitable, Callable, Optional, Union

from mini_harness.security.guardrails import DangerousCommandDetector
from mini_harness.security.path_validator import PathValidator
from mini_harness.security.permissions import Decision, PermissionDecisionEngine


BASH_TOOL_NAMES = {"bash", "bash_exec"}
FILE_TOOL_NAMES = {"read_file", "write_file", "file_read", "file_write"}


def approval_scope_for_args(args: dict[str, Any]) -> str:
    """Create a stable approval scope from tool arguments."""
    encoded = json.dumps(args, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


@dataclass
class ToolCall:
    """Represents a tool call to be executed."""
    tool_name: str
    args: dict[str, Any]
    user_id: Optional[str] = None


class SecureToolExecutor:
    """Secure executor integrating permission engine, guardrails, and user approval."""

    def __init__(
        self,
        permission_engine: PermissionDecisionEngine,
        path_validator: Optional[PathValidator] = None,
        command_detector: Optional[DangerousCommandDetector] = None,
        user_approval_callback: Optional[
            Callable[[str, ToolCall], Union[bool, Awaitable[bool]]]
        ] = None,
    ):
        """Initialize the secure tool executor.

        Args:
            permission_engine: Permission decision engine
            path_validator: Optional path validator for file operations
            command_detector: Optional dangerous command detector for bash operations
            user_approval_callback: Optional callback, sync or async, to ask user for approval;
                only a result of True approves the call
        """
        self.permission_engine = permission_engine
        self.path_validator = path_validator or PathValidator()
        self.command_detector = command_detector or DangerousCommandDetector()
        self.user_approval_callback = user_approval_callback

    def _check(self, tool_call: ToolCall, user_id: str) -> tuple[Decision, str]:
        """Run every check that precedes user approval.

        Paths are canonicalized before the approval scope is computed, so an
        approval covers the file itself rather than a symlink that may later
        point elsewhere.
        """
        path_error: Optional[ValueError] = None
        if tool_call.tool_name in FILE_TOOL_NAMES and "path" in tool_call.args:
            try:
                tool_call.args["path"] = self.path_validator.validate(tool_call.args["path"])
            except ValueError as error:
                path_error = error

        # Layer 1: Permission decision
        approval_scope = approval_scope_for_args(tool_call.args)
        decision = self.permission_engine.decide(
            tool_call.tool_name, user_id, approval_scope=approval_scope
        )
        if decision == Decision.DENY:
            raise PermissionError(f"Tool '{tool_call.tool_name}' is denied by policy")

        # Layer 2: Guardrail checks
        if tool_call.tool_name in BASH_TOOL_NAMES and "command" in tool_call.args:
            command = tool_call.args["command"]
            if self.command_detector.detect(command):
                reason = self.command_detector.get_reason(command)
                raise PermissionError(f"Dangerous command blocked: {reason}")
        if path_error is not None:
            raise PermissionError(f"Path validation failed: {path_error}")

        return decision, approval_scope

    async def execute(self, tool_call: ToolCall, executor: Callable) -> Any:
        """Execute a tool call with security checks.

        Four-layer security flow:
        1. Permission decision
        2. Guardrail checks
        3. User approval (if needed)
        4. Execute

        Args:
            tool_call: Tool call to execute
            executor: Async callable that performs the actual execution

        Returns:
            Result from executor

        Raises:
            PermissionError: If any security layer rejects the call
        """
        user_id = tool_call.user_id or "unknown"
        decision, approval_scope = self._check(tool_call, user_id)

        # Layer 3: User approval (if needed)
        if decision == Decision.ASK_USER:
            if self.user_approval_callback is None:
                raise PermissionError(
                    f"Tool '{tool_call.tool_name}' requires user approval but no approval callback provided"
                )

            approved = self.user_approval_callback(user_id, tool_call)
            if inspect.isawaitable(approved):
                approved = await approved
            if approved is not True:
                raise PermissionError(f"User rejected tool '{tool_call.tool_name}'")

            self.permission_engine.record_approval(
                user_id, tool_call.tool_name, approval_scope=approval_scope
            )

        # Layer 4: Execute
        return await executor(tool_call)

    def sync_execute(self, tool_call: ToolCall, executor: Callable) -> Any:
        """Execute a tool call synchronously (for non-async executors).

        Args:
            tool_call: Tool call to execute
            executor: Callable that performs the actual execution

        Returns:
            Result from executor

        Raises:
            PermissionError: If any security layer rejects the call
        """
        user_id = tool_call.user_id or "unknown"
        decision, approval_scope = self._check(tool_call, user_id)

        # Layer 3: User approval (if needed)
        if decision == Decision.ASK_USER:
            if self.user_approval_callback is None:
                raise PermissionError(
                    f"Tool '{tool_call.tool_name}' requires user approval but no approval callback provided"
                )

            approved = self.user_approval_callback(user_id, tool_call)
            if inspect.iscoroutine(approved):
                approved.close()
                raise PermissionError("sync_execute() requires a synchronous approval callback")
            if approved is not True:
                raise PermissionError(f"User rejected tool '{tool_call.tool_name}'")

            self.permission_engine.record_approval(
                user_id, tool_call.tool_name, approval_scope=approval_scope
            )

        # Layer 4: Execute
        return executor(tool_call)
