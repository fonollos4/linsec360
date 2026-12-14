"""SSH key and Ansible connectivity helpers."""

from __future__ import annotations

import base64
import binascii
import hashlib
import os
import re
import shlex
import stat
import subprocess
import tempfile
from pathlib import Path

import yaml

from ..config import get_settings
from ..errors import ConflictError, IntegrationUnavailable


def _ssh_dir() -> Path:
    return Path(__file__).resolve().parents[2] / ".ssh"


def private_key_path() -> Path:
    return get_settings().ansible_ssh_private_key_path.expanduser()


def _derive_public_key(private_key: Path) -> str:
    if private_key.is_symlink() or not private_key.is_file():
        raise IntegrationUnavailable("configured Ansible SSH private key is missing")
    if stat.S_IMODE(private_key.stat().st_mode) & 0o077:
        raise IntegrationUnavailable(
            "Ansible SSH private key permissions must be 600 or stricter"
        )
    try:
        result = subprocess.run(
            ["ssh-keygen", "-y", "-P", "", "-f", str(private_key)],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise IntegrationUnavailable(
            "unable to validate the Ansible SSH private key"
        ) from exc
    if result.returncode != 0:
        raise IntegrationUnavailable(
            "Ansible SSH private key is invalid or passphrase-protected"
        )
    key = result.stdout.strip()
    if len(key.split()) < 2:
        raise IntegrationUnavailable("Ansible SSH private key is invalid")
    return key


def ensure_keypair() -> tuple[Path, Path]:
    ssh_dir = _ssh_dir()
    private_key = private_key_path()
    default_private_key = ssh_dir / "id_ed25519"
    public_key = private_key.with_name(private_key.name + ".pub")

    if private_key.resolve() != default_private_key.resolve():
        _derive_public_key(private_key)
        return private_key, public_key

    if private_key.exists():
        _derive_public_key(private_key)
        return private_key, public_key

    ssh_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(ssh_dir, 0o700)

    subprocess.run(
        [
            "ssh-keygen",
            "-q",
            "-t",
            "ed25519",
            "-a",
            "64",
            "-N",
            "",
            "-C",
            "linsec-ansible",
            "-f",
            str(private_key),
        ],
        check=True,
        timeout=30,
    )
    os.chmod(private_key, 0o600)
    if public_key.exists():
        os.chmod(public_key, 0o644)
    _derive_public_key(private_key)
    return private_key, public_key


def public_key() -> str:
    try:
        private_key, _ = ensure_keypair()
        return _derive_public_key(private_key)
    except (OSError, subprocess.SubprocessError) as exc:
        raise IntegrationUnavailable("unable to provision the Ansible SSH key") from exc


def scan_host_key(
    ip: str,
    port: int,
    expected_fingerprint: str | None = None,
) -> tuple[str, str] | None:
    try:
        result = subprocess.run(
            ["ssh-keyscan", "-T", "5", "-p", str(port), "-t", "ed25519,rsa", ip],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    scanned_keys: dict[str, tuple[str, str]] = {}
    for line in result.stdout.splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 3:
            continue
        try:
            encoded = parts[2].encode("ascii")
            blob = base64.b64decode(encoded, validate=True)
        except (UnicodeEncodeError, ValueError, binascii.Error):
            continue
        digest = (
            base64.b64encode(hashlib.sha256(blob).digest()).decode("ascii").rstrip("=")
        )
        host = ip if port == 22 else f"[{ip}]:{port}"
        scanned_keys[parts[1]] = (
            f"{host} {parts[1]} {parts[2]}",
            f"SHA256:{digest}",
        )
    if expected_fingerprint:
        for entry in scanned_keys.values():
            if entry[1] == expected_fingerprint:
                return entry
    for key_type in ("ssh-ed25519", "ssh-rsa"):
        if key_type in scanned_keys:
            return scanned_keys[key_type]
    return next(iter(scanned_keys.values()), None)


def scan_fingerprint(ip: str, port: int) -> str | None:
    scanned = scan_host_key(ip, port)
    return scanned[1] if scanned else None


def verify_host_key(
    ip: str,
    port: int,
    expected_fingerprint: str,
    *,
    action: str,
) -> tuple[str, str]:
    """Scan a host key and require it to match an out-of-band fingerprint.

    Returns the ``known_hosts`` entry and fingerprint to reuse for the
    subsequent SSH operation. ``action`` completes the error message shown
    when the live fingerprint differs from the approved one.
    """
    scanned = scan_host_key(ip, port, expected_fingerprint=expected_fingerprint)
    if scanned is None:
        raise IntegrationUnavailable("unable to verify the current SSH fingerprint")
    known_hosts_entry, fingerprint = scanned
    if fingerprint != expected_fingerprint:
        raise ConflictError(
            f"SSH fingerprint changed; verify it again before {action}"
        )
    return known_hosts_entry, fingerprint


def _ansible_connect_environment() -> dict[str, str]:
    """Connection settings for pre-provisioned service-account SSH keys.

    Fingerprints are deliberately not scanned, pinned, or compared: the admin
    provisions the service account and its key out of band before onboarding.
    """
    environment = os.environ.copy()
    environment["ANSIBLE_HOST_KEY_CHECKING"] = "False"
    environment["ANSIBLE_SSH_ARGS"] = (
        "-o UserKnownHostsFile=/dev/null "
        "-o GlobalKnownHostsFile=/dev/null "
        "-o StrictHostKeyChecking=no"
    )
    environment["ANSIBLE_TIMEOUT"] = "10"
    return environment


def _write_test_inventory(
    *, host_name: str, ip: str, ansible_user: str, ansible_port: int, private_key: Path
) -> Path:
    inventory = {
        "all": {
            "hosts": {
                host_name: {
                    "ansible_host": ip,
                    "ansible_user": ansible_user,
                    "ansible_port": ansible_port,
                    "ansible_private_key_file": str(private_key),
                }
            }
        }
    }
    descriptor, path = tempfile.mkstemp(
        prefix="linsec-ssh-test-", suffix=".yml"
    )
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        yaml.safe_dump(inventory, handle, sort_keys=False)
    os.chmod(path, 0o600)
    return Path(path)


def _distribution_from_output(output: str) -> str | None:
    match = re.search(
        r"\b(ubuntu|debian|rocky|almalinux|rhel|redhat|centos|fedora)\b",
        output,
        re.IGNORECASE,
    )
    if not match:
        return None
    value = match.group(1).lower()
    return {
        "redhat": "RHEL",
        "rhel": "RHEL",
        "almalinux": "AlmaLinux",
        "rocky": "Rocky",
        "ubuntu": "Ubuntu",
        "debian": "Debian",
        "centos": "RHEL",
        "fedora": "RHEL",
    }[value]


def detect_distribution(
    *,
    host_name: str,
    ip: str,
    ansible_user: str,
    ansible_port: int,
    password: str | None = None,
) -> str | None:
    """Detect the Linux distribution with the provisioned account."""
    if password is not None:
        reachable, output = _password_ssh_output(
            ip=ip,
            port=ansible_port,
            user=ansible_user,
            password=password,
            known_hosts_entry="",
            remote_command=". /etc/os-release && echo $ID",
        )
        return _distribution_from_output(output) if reachable else None
    private_key, _ = ensure_keypair()
    inventory_path = _write_test_inventory(
        host_name=host_name,
        ip=ip,
        ansible_user=ansible_user,
        ansible_port=ansible_port,
        private_key=private_key,
    )
    try:
        result = subprocess.run(
            [
                "ansible",
                "-i",
                str(inventory_path),
                "-m",
                "ansible.builtin.shell",
                "-a",
                ". /etc/os-release && echo $ID",
                host_name,
            ],
            capture_output=True,
            text=True,
            timeout=30,
            env=_ansible_connect_environment(),
        )
        return _distribution_from_output(result.stdout + "\n" + result.stderr)
    except (OSError, subprocess.SubprocessError):
        return None
    finally:
        inventory_path.unlink(missing_ok=True)


def test_connection(
    *,
    host_name: str,
    ip: str,
    ansible_user: str,
    ansible_port: int,
    known_hosts_entry: str | None = None,
) -> tuple[bool, str, str]:
    """Test SSH reachability without fingerprint checks.

    ``known_hosts_entry`` is accepted for compatibility with older callers but
    intentionally ignored.
    """
    private_key, _ = ensure_keypair()
    inventory_path: Path | None = None
    try:
        inventory_path = _write_test_inventory(
            host_name=host_name,
            ip=ip,
            ansible_user=ansible_user,
            ansible_port=ansible_port,
            private_key=private_key,
        )
        environment = _ansible_connect_environment()
        result = subprocess.run(
            [
                "ansible",
                "-i",
                str(inventory_path),
                "-m",
                "ansible.builtin.ping",
                host_name,
            ],
            capture_output=True,
            text=True,
            timeout=30,
            env=environment,
        )
        output = (result.stdout + "\n" + result.stderr).strip()
        if result.returncode == 0:
            return True, output[-2000:], "Reachable"
        return False, output[-2000:], "SSH connection failed"
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc), "SSH connection failed"
    finally:
        if inventory_path is not None:
            inventory_path.unlink(missing_ok=True)


def _password_ssh_output(
    *,
    ip: str,
    port: int,
    user: str,
    password: str,
    known_hosts_entry: str,
    remote_command: str,
) -> tuple[bool, str]:
    known_hosts_path: Path | None = None
    read_fd: int | None = None
    write_fd: int | None = None
    try:
        if known_hosts_entry:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", suffix=".known_hosts", delete=False
            ) as handle:
                handle.write(known_hosts_entry + "\n")
                known_hosts_path = Path(handle.name)
            os.chmod(known_hosts_path, 0o600)
            host_key_options = [
                "-o",
                f"UserKnownHostsFile={known_hosts_path}",
                "-o",
                "GlobalKnownHostsFile=/dev/null",
                "-o",
                "StrictHostKeyChecking=yes",
            ]
        else:
            # No fingerprint is scanned or pinned: same policy as key auth.
            host_key_options = [
                "-o",
                "UserKnownHostsFile=/dev/null",
                "-o",
                "GlobalKnownHostsFile=/dev/null",
                "-o",
                "StrictHostKeyChecking=no",
            ]

        read_fd, write_fd = os.pipe()
        os.write(write_fd, password.encode("utf-8") + b"\n")
        os.close(write_fd)
        write_fd = None

        result = subprocess.run(
            [
                "sshpass",
                "-d",
                str(read_fd),
                "ssh",
                "-p",
                str(port),
                *host_key_options,
                "-o",
                "ConnectTimeout=10",
                "-o",
                "PreferredAuthentications=password,keyboard-interactive",
                "-o",
                "PubkeyAuthentication=no",
                "-o",
                "NumberOfPasswordPrompts=1",
                f"{user}@{ip}",
                remote_command,
            ],
            capture_output=True,
            text=True,
            timeout=30,
            pass_fds=(read_fd,),
        )
    except (OSError, subprocess.SubprocessError):
        return False, ""
    else:
        output = (result.stdout + "\n" + result.stderr).strip()
        # Defensive: SSH never echoes the password, but diagnostics must not
        # leak it if a tool ever does.
        return result.returncode == 0, output.replace(password, "***")
    finally:
        if write_fd is not None:
            os.close(write_fd)
        if read_fd is not None:
            os.close(read_fd)
        if known_hosts_path is not None:
            known_hosts_path.unlink(missing_ok=True)


def _password_ssh(
    *,
    ip: str,
    port: int,
    user: str,
    password: str,
    known_hosts_entry: str,
    remote_command: str,
) -> bool:
    reachable, _ = _password_ssh_output(
        ip=ip,
        port=port,
        user=user,
        password=password,
        known_hosts_entry=known_hosts_entry,
        remote_command=remote_command,
    )
    return reachable


def test_password_connection_output(
    *,
    ip: str,
    port: int,
    user: str,
    password: str,
    known_hosts_entry: str,
) -> tuple[bool, str]:
    return _password_ssh_output(
        ip=ip,
        port=port,
        user=user,
        password=password,
        known_hosts_entry=known_hosts_entry,
        remote_command="true",
    )


def test_password_connection(
    *,
    ip: str,
    port: int,
    user: str,
    password: str,
    known_hosts_entry: str,
) -> bool:
    reachable, _ = test_password_connection_output(
        ip=ip,
        port=port,
        user=user,
        password=password,
        known_hosts_entry=known_hosts_entry,
    )
    return reachable


def install_public_key_with_password(
    *,
    ip: str,
    port: int,
    user: str,
    password: str,
    known_hosts_entry: str,
) -> bool:
    quoted_key = shlex.quote(public_key())
    remote_command = (
        "umask 077; mkdir -p ~/.ssh && chmod 700 ~/.ssh && "
        "touch ~/.ssh/authorized_keys && "
        f"if ! grep -Fqx -- {quoted_key} ~/.ssh/authorized_keys; then "
        f"printf '%s\\n' {quoted_key} >> ~/.ssh/authorized_keys; fi && "
        "chmod 600 ~/.ssh/authorized_keys"
    )
    return _password_ssh(
        ip=ip,
        port=port,
        user=user,
        password=password,
        known_hosts_entry=known_hosts_entry,
        remote_command=remote_command,
    )
