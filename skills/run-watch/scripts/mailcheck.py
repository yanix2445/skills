"""Validate private preferences and fresh, read-only host observations. No transport."""

from email.headerregistry import HeaderRegistry


def address(value):
    if not isinstance(value, str) or any(ord(c) < 32 for c in value):
        raise ValueError("Invalid mailbox")
    try:
        header = HeaderRegistry()("To", value)
        box, = header.addresses
        if header.defects or header.groups[0].display_name or not box.domain:
            raise ValueError
        return box.addr_spec.casefold()
    except Exception as exc:
        raise ValueError("Expected one mailbox") from exc


def validate(cfg):
    if cfg["delivery"] not in ("archive", "manual", "automatic"):
        raise ValueError("Invalid delivery mode")
    if cfg["provider"] not in ("", "gmail", "outlook", "smtp", "resend"):
        raise ValueError("Unknown mail provider")
    if cfg["delivery"] != "archive":
        if not cfg["provider"]:
            raise ValueError("Choose a mail provider")
        address(cfg["sender"])
        address(cfg["recipient"])


def status(cfg, provider, sender, problem):
    if cfg["delivery"] == "archive":
        return "archive-only"
    if problem:
        return problem
    if not sender or not provider:
        return "unchecked"
    if provider != cfg["provider"] or address(sender) != address(cfg["sender"]):
        return "identity-mismatch"
    return "verified"
