"""Shared field validators must behave identically across schemas."""

import pytest
from pydantic import ValidationError

from backend.schemas import (
    HostCreate,
    HostPasswordRequest,
    HostUpdate,
    SSHFingerprintScanRequest,
)


@pytest.mark.parametrize(
    "factory",
    [
        lambda: HostCreate(name="web01", ip="::1", environment="production"),
        lambda: HostUpdate(ip="::1"),
        lambda: SSHFingerprintScanRequest(ip="::1"),
    ],
)
def test_ipv4_rejected_consistently(factory):
    with pytest.raises(ValidationError, match="invalid IPv4 address"):
        factory()


@pytest.mark.parametrize(
    "factory",
    [
        lambda: HostCreate(name="web01", ip="10.0.0.1", environment="production"),
        lambda: HostUpdate(),
    ],
)
def test_ipv4_accepted_consistently(factory):
    assert factory() is not None


@pytest.mark.parametrize(
    "factory",
    [
        lambda: HostPasswordRequest(password="line\nbreak"),
        lambda: HostCreate(
            name="web01",
            ip="10.0.0.1",
            environment="production",
            ansible_password="line\rbreak",
        ),
    ],
)
def test_multiline_password_rejected_consistently(factory):
    with pytest.raises(ValidationError, match="password must be a single line"):
        factory()


@pytest.mark.parametrize(
    "factory",
    [
        lambda: HostCreate(
            name="web01",
            ip="10.0.0.1",
            environment="production",
            ssh_key_reference="key\tname",
        ),
        lambda: HostUpdate(ssh_key_reference="key\tname"),
    ],
)
def test_ssh_key_reference_rejected_consistently(factory):
    with pytest.raises(ValidationError, match="invalid SSH key reference"):
        factory()
