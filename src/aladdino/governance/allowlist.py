"""DEV-024 — Allowlist d'operations ORCHESTRATOR (roadmap §10, §O-2).

Aucune commande libre : seules les operations declarees ici peuvent etre
executees, avec des arguments typés et des preconditions explicites.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class AllowlistError(ValueError):
    pass


class OperationId(str, Enum):
    ECHO_ANALYSIS = "echo_analysis"
    SENSITIVE_PROPOSAL = "sensitive_proposal"
    MODEL_INVOKE = "model_invoke"
    MERGE_STAGING_TO_CANONICAL = "merge_staging_to_canonical"
    DEPLOY_PILOT = "deploy_pilot"
    ROLLBACK_DEPLOY = "rollback_deploy"


FORBIDDEN_OPERATION_IDS = frozenset({
    "RUN_SHELL",
    "RUN_POWERSHELL",
    "EXECUTE_COMMAND",
    "ARBITRARY_EXEC",
    "DELETE_FILES",
    "DROP_DATABASE",
    "FORCE_PUSH",
    "MERGE_CANONICAL",
})


@dataclass(frozen=True)
class ArgSpec:
    name: str
    type: str  # "str", "int", "bool", "list_str", "dict"
    required: bool = True


@dataclass(frozen=True)
class OperationSpec:
    operation_id: str
    description: str
    args: tuple[ArgSpec, ...]
    preconditions: tuple[str, ...]
    side_effects: tuple[str, ...]


ALLOWLIST: dict[str, OperationSpec] = {
    OperationId.ECHO_ANALYSIS.value: OperationSpec(
        operation_id="echo_analysis",
        description="Analyse de test : renvoie le payload tel quel.",
        args=(ArgSpec("payload", "dict", required=True),),
        preconditions=("task.state == AUTHORIZED",),
        side_effects=("aucun (lecture seule)",),
    ),
    OperationId.SENSITIVE_PROPOSAL.value: OperationSpec(
        operation_id="sensitive_proposal",
        description="Proposition sensible : requiert une approbation humaine.",
        args=(
            ArgSpec("proposal", "dict", required=True),
            ArgSpec("rationale", "str", required=True),
        ),
        preconditions=(
            "task.state == AUTHORIZED",
            "human_approval present",
        ),
        side_effects=("cree un HumanApprovalRecord",),
    ),
    OperationId.MODEL_INVOKE.value: OperationSpec(
        operation_id="model_invoke",
        description="Invocation d'un modele via le registre.",
        args=(
            ArgSpec("model_id", "str", required=True),
            ArgSpec("prompt", "str", required=True),
            ArgSpec("max_tokens", "int", required=False),
        ),
        preconditions=("registry.model_exists(model_id)",),
        side_effects=("appel reseau ou local au modele",),
    ),
    OperationId.MERGE_STAGING_TO_CANONICAL.value: OperationSpec(
        operation_id="merge_staging_to_canonical",
        description="Merge d'un staging vers la branche canonique (apres GO humain).",
        args=(
            ArgSpec("staging_path", "str", required=True),
            ArgSpec("canonical_branch", "str", required=True),
            ArgSpec("go_id", "str", required=True),
        ),
        preconditions=(
            "task.state == VERIFIED",
            "go_approval consumed atomiquement",
            "branch non protegee ou GO valide",
        ),
        side_effects=("ecriture dans la zone canonique",),
    ),
    OperationId.DEPLOY_PILOT.value: OperationSpec(
        operation_id="deploy_pilot",
        description="Deploiement en zone pilote (pas en production).",
        args=(
            ArgSpec("artifact_sha256", "str", required=True),
            ArgSpec("target", "str", required=True),
            ArgSpec("go_id", "str", required=True),
        ),
        preconditions=(
            "artifact verifie par hash",
            "go_approval consumed atomiquement",
        ),
        side_effects=("ecriture dans la zone pilote",),
    ),
    OperationId.ROLLBACK_DEPLOY.value: OperationSpec(
        operation_id="rollback_deploy",
        description="Rollback d'un deploiement precedent.",
        args=(
            ArgSpec("target", "str", required=True),
            ArgSpec("to_version", "str", required=True),
            ArgSpec("go_id", "str", required=True),
        ),
        preconditions=("go_approval consumed atomiquement",),
        side_effects=("retour a la version precedente",),
    ),
}


def is_allowed(operation_id: str) -> bool:
    if operation_id in FORBIDDEN_OPERATION_IDS:
        return False
    return operation_id in ALLOWLIST


def get_spec(operation_id: str) -> OperationSpec:
    if operation_id in FORBIDDEN_OPERATION_IDS:
        raise AllowlistError(f"operation interdite: {operation_id}")
    spec = ALLOWLIST.get(operation_id)
    if spec is None:
        raise AllowlistError(f"operation inconnue: {operation_id}")
    return spec


_TYPE_CHECKS = {
    "str": lambda v: isinstance(v, str),
    "int": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "bool": lambda v: isinstance(v, bool),
    "list_str": lambda v: isinstance(v, (list, tuple)) and all(isinstance(x, str) for x in v),
    "dict": lambda v: isinstance(v, dict),
}


def validate_args(operation_id: str, args: dict[str, Any]) -> tuple[bool, str]:
    try:
        spec = get_spec(operation_id)
    except AllowlistError as exc:
        return False, str(exc)
    if not isinstance(args, dict):
        return False, "args doit etre un dict"
    known_names = {a.name for a in spec.args}
    for key in args:
        if key not in known_names:
            return False, f"argument inconnu: {key}"
    for arg in spec.args:
        if arg.name not in args:
            if arg.required:
                return False, f"argument requis manquant: {arg.name}"
            continue
        value = args[arg.name]
        checker = _TYPE_CHECKS.get(arg.type)
        if checker is None:
            return False, f"type non supporte: {arg.type}"
        if not checker(value):
            return False, f"type incorrect pour {arg.name}: attendu {arg.type}"
    return True, "OK"