"""Fail-closed contribution permission gate; no personal identifiers."""
from dataclasses import dataclass

POLICY_VERSION = "2026-12-23"

@dataclass(frozen=True)
class Consent:
    policy_version: str
    adult_confirmed: bool = False
    upload_permission: bool = False
    reuse_permission: bool = False
    training_permission: bool = False
    rights_cleared: bool = False
    withdrawn: bool = False

def allowed(consent: Consent, purpose: str) -> bool:
    if consent.policy_version != POLICY_VERSION:
        return False
    if consent.adult_confirmed is not True or consent.upload_permission is not True:
        return False
    if purpose == "generate":
        return True
    if consent.withdrawn is not False or consent.rights_cleared is not True:
        return False
    if purpose == "reuse":
        return consent.reuse_permission is True
    if purpose == "train":
        return consent.reuse_permission is True and consent.training_permission is True
    return False
