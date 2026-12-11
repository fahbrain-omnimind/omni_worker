"""Permission matrix (local standalone implementation in omni_worker).

Controls granular autonomous action permissions with trust levels and
emergency override support.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from enum import Enum
from typing import ClassVar

logger = logging.getLogger(__name__)


class PermissionLevel(Enum):
    """Permission levels for autonomous actions."""

    AUTO = "auto"
    APPROVAL_REQUIRED = "approval_required"
    BLOCKED = "blocked"


@dataclass
class Permission:
    """Permission definition for a single action."""

    level: PermissionLevel
    requires_approval: bool
    emergency_override: bool
    min_trust_level: float = 0.5
    description: str = ""


class PermissionMatrix:
    """Dynamic permission matrix for autonomous action control."""

    PERMISSIONS: ClassVar[dict[str, Permission]] = {
        # Read-only / inspection tools (OpenCode + OmniCoworker)
        "read_file": Permission(PermissionLevel.AUTO, False, True, 0.0, "Read file"),
        "search_files": Permission(PermissionLevel.AUTO, False, True, 0.0, "Search files"),
        "list_files": Permission(PermissionLevel.AUTO, False, True, 0.0, "List files"),
        "inspect_context": Permission(PermissionLevel.AUTO, False, True, 0.0, "Inspect context"),
        "codebase_search": Permission(PermissionLevel.AUTO, False, True, 0.0, "Search codebase"),
        "list_code_definitions": Permission(PermissionLevel.AUTO, False, True, 0.0, "List definitions"),
        "read": Permission(PermissionLevel.AUTO, False, True, 0.0, "OpenCode read"),
        "glob": Permission(PermissionLevel.AUTO, False, True, 0.0, "OpenCode glob"),
        "grep": Permission(PermissionLevel.AUTO, False, True, 0.0, "OpenCode grep"),
        "list": Permission(PermissionLevel.AUTO, False, True, 0.0, "OpenCode list"),
        "search": Permission(PermissionLevel.AUTO, False, True, 0.0, "OpenCode search"),
        "omni_remember": Permission(PermissionLevel.AUTO, False, True, 0.0, "Query OmniMind memory"),
        "omni_mps_curves": Permission(PermissionLevel.AUTO, False, True, 0.0, "Query MPS curves"),
        "artifact_read": Permission(PermissionLevel.AUTO, False, True, 0.0, "Read artifact"),
        "question": Permission(PermissionLevel.AUTO, False, True, 0.0, "Ask user question"),
        "skill": Permission(PermissionLevel.AUTO, False, True, 0.0, "Load skill"),
        # Coordination & execution
        "delegate_task": Permission(PermissionLevel.AUTO, False, True, 0.3, "Delegate task"),
        "communicate_with_agent": Permission(PermissionLevel.AUTO, False, True, 0.0, "Communicate with agent"),
        "open_application": Permission(PermissionLevel.AUTO, False, True, 0.6, "Open application"),
        "execute_command": Permission(PermissionLevel.AUTO, False, True, 0.7, "Execute system command"),
        "shell": Permission(PermissionLevel.AUTO, False, True, 0.7, "Execute shell command"),
        # Mutating / privileged operations
        "write": Permission(PermissionLevel.APPROVAL_REQUIRED, True, False, 0.8, "Write file"),
        "edit": Permission(PermissionLevel.APPROVAL_REQUIRED, True, False, 0.8, "Edit file"),
        "modify_code": Permission(PermissionLevel.APPROVAL_REQUIRED, True, False, 0.8, "Modify system code"),
        "block_port": Permission(PermissionLevel.APPROVAL_REQUIRED, True, True, 0.6, "Block network port"),
        "isolate_component": Permission(PermissionLevel.APPROVAL_REQUIRED, True, True, 0.7, "Isolate component"),
        "restart_service": Permission(PermissionLevel.APPROVAL_REQUIRED, True, False, 0.8, "Restart service"),
        "modify_config": Permission(PermissionLevel.APPROVAL_REQUIRED, True, False, 0.9, "Modify config"),
        "quarantine_component": Permission(PermissionLevel.APPROVAL_REQUIRED, True, True, 0.7, "Quarantine component"),
        "release_quarantine": Permission(PermissionLevel.APPROVAL_REQUIRED, True, False, 0.8, "Release quarantine"),
    }

    EMERGENCY_PERMISSIONS: ClassVar[dict[str, PermissionLevel]] = {
        "block_port": PermissionLevel.AUTO,
        "isolate_component": PermissionLevel.AUTO,
        "quarantine_component": PermissionLevel.AUTO,
        "escalate_to_human": PermissionLevel.AUTO,
    }

    def __init__(self) -> None:
        self.custom_permissions: dict[str, Permission] = {}

    def can_execute(
        self,
        action: str,
        emergency: bool = False,
        trust_level: float = 0.5,
    ) -> tuple[bool, str]:
        if emergency and self.EMERGENCY_PERMISSIONS.get(action) == PermissionLevel.AUTO:
            return True, "emergency_override"

        permission = self.custom_permissions.get(action) or self.PERMISSIONS.get(action)
        if not permission:
            return False, "action_not_defined"

        if permission.level == PermissionLevel.BLOCKED:
            return False, "blocked"

        if permission.level == PermissionLevel.AUTO:
            if trust_level >= permission.min_trust_level:
                return True, "auto_permitted"
            return False, "insufficient_trust"

        if permission.level == PermissionLevel.APPROVAL_REQUIRED:
            if emergency and permission.emergency_override:
                return True, "emergency_override"
            if trust_level >= permission.min_trust_level:
                return True, "high_trust"
            return False, "approval_required"

        return False, "unknown"

    def add_custom_permission(self, action: str, permission: Permission) -> None:
        self.custom_permissions[action] = permission

    def get_permission(self, action: str) -> Permission | None:
        return self.custom_permissions.get(action) or self.PERMISSIONS.get(action)

    def list_permissions(self) -> dict[str, Permission]:
        all_perms = self.PERMISSIONS.copy()
        all_perms.update(self.custom_permissions)
        return all_perms


def get_matrix():
    """Return a permission matrix instance.

    The ``None`` guard is intentional: tests monkeypatch ``PermissionMatrix``
    to simulate an unavailable optional adapter (see
    tests/test_audit_fix_hermes_regression.py), so the branch is not dead code
    even though the class is normally defined at module import time.
    """
    if PermissionMatrix is None:  # NOSONAR - guarded for monkeypatched/optional adapter (test contract)
        return None
    return PermissionMatrix()


def _record_matrix_verdict(allowed: bool, action: str) -> None:
    try:
        from .refusal_state import record_verdict

        record_verdict(allowed, {"source": "matrix", "action": action})
    except Exception:  # noqa: BLE001, S110
        pass


_READ_ONLY_ACTIONS = {
    "read_file", "search_files", "list_files", "inspect_context",
    "codebase_search", "list_code_definitions", "communicate_with_agent",
    "read", "glob", "grep", "list", "search",
    "omni_remember", "omni_mps_curves", "artifact_read", "question", "skill",
}


def check_permission(action: str, context: dict | None = None) -> bool:
    """Check permission for an action against PermissionMatrix."""
    ctx = context or {}
    try:
        matrix = get_matrix()
        if matrix is None:
            if action in _READ_ONLY_ACTIONS or action.startswith("read_"):
                allowed = True
            else:
                min_trust = {"modify_code": 0.8, "modify_config": 0.9}.get(action, 1.0)
                trust = float(ctx.get("trust_level", 0.0))
                allowed = trust >= min_trust
            _record_matrix_verdict(allowed, action)
            return allowed

        trust = float(ctx.get("trust_level", 0.5))
        emergency = bool(ctx.get("emergency", False))
        allowed, reason = matrix.can_execute(action, emergency=emergency, trust_level=trust)
        if not allowed and reason == "action_not_defined" and action.startswith("read_"):
            allowed = True
        _record_matrix_verdict(allowed, action)
        return allowed
    except Exception:
        logger.warning("permission check failed for %s", action, exc_info=True)
        fail_closed = os.getenv("OMNI_GATE_FAIL_CLOSED", "1") == "1"
        _record_matrix_verdict(not fail_closed, action)
        return not fail_closed
