"""Generate Ansible inventories from the database (single source of truth)."""

from __future__ import annotations

import contextlib
import os
import tempfile
from collections.abc import Mapping
from pathlib import Path

import yaml
from sqlalchemy.orm import Session

from .. import models
from ..config import get_settings
from ..errors import NotFoundError


def build_inventory(
    hosts: list[models.Host],
    passwords_by_name: Mapping[str, str] | None = None,
) -> dict:
    private_key_path = str(get_settings().ansible_ssh_private_key_path)
    children: dict[str, dict] = {}
    for host in hosts:
        group_names = [group.name for group in host.groups] or ["ungrouped"]
        for group_name in group_names:
            group = children.setdefault(group_name, {"hosts": {}})
            host_vars = {
                "ansible_host": host.ip,
                "ansible_user": host.ansible_user,
                "ansible_port": host.ansible_port,
                "ansible_private_key_file": private_key_path,
                "linsec_ssh_key_reference": host.ssh_key_reference,
                "linsec_security_level": host.security_level,
            }
            password = (passwords_by_name or {}).get(host.name)
            if password is not None:
                # A stored password is authoritative: drop the key and tell SSH
                # not to offer it, so the connection really uses the password.
                host_vars.pop("ansible_private_key_file")
                host_vars["ansible_password"] = password
                host_vars["ansible_become_password"] = password
                host_vars["ansible_ssh_common_args"] = (
                    "-o PreferredAuthentications=password,keyboard-interactive "
                    "-o PubkeyAuthentication=no "
                    "-o NumberOfPasswordPrompts=1"
                )
            group["hosts"][host.name] = host_vars
    return {"all": {"children": children}}


def get_environment(db: Session, name: str) -> models.Environment:
    environment = (
        db.query(models.Environment)
        .filter(models.Environment.name == name)
        .one_or_none()
    )
    if environment is None:
        raise NotFoundError("environment not found")
    return environment


def _environment_hosts(db: Session, environment_name: str) -> list[models.Host]:
    environment = get_environment(db, environment_name)
    return (
        db.query(models.Host)
        .filter(models.Host.environment_id == environment.id)
        .order_by(models.Host.name)
        .all()
    )


def _write_inventory_file(
    payload: dict,
    directory: Path,
    *,
    prefix: str,
    replace_to: Path | None = None,
) -> Path:
    """Write an inventory atomically with private permissions.

    Returns the temporary path, or ``replace_to`` when the file was moved
    into place.
    """
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    descriptor, temporary_path = tempfile.mkstemp(
        prefix=prefix,
        suffix=".yml",
        dir=directory,
    )
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            yaml.safe_dump(
                payload,
                handle,
                default_flow_style=False,
                sort_keys=False,
            )
            handle.flush()
            os.fsync(handle.fileno())
        if replace_to is not None:
            os.replace(temporary_path, replace_to)
            return replace_to
    except Exception:
        with contextlib.suppress(OSError):
            os.close(descriptor)
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary_path)
        raise
    return Path(temporary_path)


def write_inventory(db: Session, environment_name: str) -> Path:
    hosts = _environment_hosts(db, environment_name)
    directory = get_settings().inventories_dir / environment_name
    return _write_inventory_file(
        build_inventory(hosts),
        directory,
        prefix=".hosts-",
        replace_to=directory / "hosts.yml",
    )


def write_deployment_inventory(
    db: Session,
    environment_name: str,
    passwords_by_name: Mapping[str, str],
    directory: Path,
) -> Path:
    hosts = _environment_hosts(db, environment_name)
    return _write_inventory_file(
        build_inventory(hosts, passwords_by_name),
        directory,
        prefix="linsec-inventory-",
    )
