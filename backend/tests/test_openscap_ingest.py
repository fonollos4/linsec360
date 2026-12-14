"""Regression tests for OpenSCAP result parsing and ingestion.

The fixtures follow the documents produced by ``oscap xccdf eval --results``
and ``--results-arf``: the profile is a ``<profile idref>`` child, unselected
rules are reported as ``notselected`` and SSG descriptions wrap their text in
XHTML elements.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.errors import DomainError
from backend.services.openscap_profile_service import PROFILE_SOURCES
from backend.services.oscap_service import MAX_ARTIFACT_BYTES, parse_xccdf

from .conftest import create_host

XCCDF_RESULTS = """<?xml version="1.0" encoding="UTF-8"?>
<Benchmark xmlns="http://checklists.nist.gov/xccdf/1.2" id="xccdf_org.ssgproject.content_benchmark_TEST">
  <Group id="rules">
    <Rule id="rule-ssh" severity="high">
      <title>Disable root SSH login</title>
      <description>
        <xhtml:p xmlns:xhtml="http://www.w3.org/1999/xhtml">Root must not log in over SSH.</xhtml:p>
      </description>
    </Rule>
  </Group>
  <TestResult id="xccdf_org.open-scap_testresult_xccdf_org.ssgproject.content_profile_cis_level1_server">
    <profile idref="xccdf_org.ssgproject.content_profile_cis_level1_server"/>
    <rule-result idref="rule-ssh" severity="high">
      <result>fail</result>
    </rule-result>
    <rule-result idref="rule-audit">
      <result>notselected</result>
    </rule-result>
    <score system="urn:xccdf:scoring:default" maximum="100">0.0</score>
  </TestResult>
</Benchmark>
"""

ARF_REPORT = """<?xml version="1.0" encoding="UTF-8"?>
<arf:asset-report-collection xmlns:arf="http://scap.nist.gov/schema/asset-reporting-format/1.1"
                             xmlns:xccdf="http://checklists.nist.gov/xccdf/1.2"
                             id="scap_org.open-scap_arf_collection_test">
  <xccdf:Benchmark id="xccdf_org.ssgproject.content_benchmark_TEST">
    <xccdf:Rule id="rule-ssh" severity="high">
      <xccdf:title>Disable root SSH login</xccdf:title>
    </xccdf:Rule>
  </xccdf:Benchmark>
  <arf:reports>
    <arf:report id="report1">
      <arf:content>
        <xccdf:TestResult id="xccdf_org.open-scap_testresult_xccdf_org.ssgproject.content_profile_cis_level1_server">
          <xccdf:profile idref="xccdf_org.ssgproject.content_profile_cis_level1_server"/>
          <xccdf:rule-result idref="rule-ssh" severity="high">
            <xccdf:result>pass</xccdf:result>
          </xccdf:rule-result>
        </xccdf:TestResult>
      </arf:content>
    </arf:report>
  </arf:reports>
</arf:asset-report-collection>
"""


def _findings(parsed: dict) -> dict[str, dict]:
    return {finding["rule_id"]: finding for finding in parsed["findings"]}


def test_parse_xccdf_uses_the_profile_idref_and_normalizes_notselected():
    parsed = parse_xccdf(XCCDF_RESULTS)

    # The TestResult id is not a profile: the UI feeds this value back to the
    # playbooks, which resolve it to a bundled data stream.
    assert parsed["profile"] == (
        "xccdf_org.ssgproject.content_profile_cis_level1_server"
    )
    assert parsed["score"] == 0.0
    findings = _findings(parsed)
    assert findings["rule-audit"]["result"] == "not_selected"
    assert findings["rule-ssh"]["result"] == "fail"


def test_parse_xccdf_keeps_the_full_nested_description():
    parsed = parse_xccdf(XCCDF_RESULTS)
    finding = _findings(parsed)["rule-ssh"]
    assert finding["title"] == "Disable root SSH login"
    assert finding["description"] == "Root must not log in over SSH."


def test_parse_xccdf_accepts_arf_wrappers():
    parsed = parse_xccdf(ARF_REPORT)
    assert parsed["profile"] == (
        "xccdf_org.ssgproject.content_profile_cis_level1_server"
    )
    assert parsed["passed"] == 1
    assert _findings(parsed)["rule-ssh"]["title"] == "Disable root SSH login"


def test_parse_xccdf_reports_an_unknown_score_when_nothing_is_scored():
    # oscap writes 0.0 when every rule is notapplicable/notselected; that is
    # not 0% compliance but an unknown score.
    parsed = parse_xccdf(
        """<?xml version="1.0"?>
<Benchmark xmlns="http://checklists.nist.gov/xccdf/1.2" id="b">
  <TestResult id="r">
    <rule-result idref="rule-1"><result>notapplicable</result></rule-result>
    <rule-result idref="rule-2"><result>notselected</result></rule-result>
    <score>0.0</score>
  </TestResult>
</Benchmark>"""
    )
    assert parsed["score"] is None
    assert parsed["passed"] == 0 and parsed["failed"] == 0


def test_ingest_limit_accommodates_the_bundled_data_streams():
    largest = max(source.size_bytes for source in PROFILE_SOURCES)
    assert largest < MAX_ARTIFACT_BYTES


def test_parse_xccdf_accepts_strings_with_an_encoding_declaration():
    # ElementTree raises ValueError for a str carrying an encoding
    # declaration; ingestion must not turn that into a 500.
    parsed = parse_xccdf(XCCDF_RESULTS)
    assert parsed["findings"]

    with pytest.raises(DomainError):
        parse_xccdf('<html xmlns="http://www.w3.org/1999/xhtml">not a report</html>')


def test_ingest_rejects_an_unknown_xml_encoding(client: TestClient, csrf_headers):
    headers = csrf_headers()
    create_host(client, headers)
    response = client.post(
        "/api/v1/compliance/scans",
        headers=headers,
        json={
            "host_name": "web01",
            "content": '<?xml version="1.0" encoding="bogus"?><Benchmark/>',
        },
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "domain_error"


def test_ingest_rejects_entity_expansion(client: TestClient, csrf_headers):
    headers = csrf_headers()
    create_host(client, headers)
    payload = """<?xml version="1.0"?>
<!DOCTYPE lolz [
  <!ENTITY lol "lol">
  <!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">
  <!ENTITY lol3 "&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;">
]>
<Benchmark xmlns="http://checklists.nist.gov/xccdf/1.2" id="b">
  <TestResult id="r">
    <rule-result idref="rule-&lol3;"><result>pass</result></rule-result>
  </TestResult>
</Benchmark>"""
    response = client.post(
        "/api/v1/compliance/scans",
        headers=headers,
        json={"host_name": "web01", "content": payload},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "domain_error"
    assert "DOCTYPE" in response.json()["error"]["message"]


def test_ingest_rejects_well_formed_xml_that_is_not_a_scap_report(
    client: TestClient, csrf_headers
):
    headers = csrf_headers()
    create_host(client, headers)
    response = client.post(
        "/api/v1/compliance/scans",
        headers=headers,
        json={"host_name": "web01", "content": "<html><body>hi</body></html>"},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "domain_error"
    assert "not an OpenSCAP" in response.json()["error"]["message"]


def test_ingest_persists_the_real_report_format(client: TestClient, csrf_headers):
    headers = csrf_headers()
    create_host(client, headers)
    response = client.post(
        "/api/v1/compliance/scans",
        headers=headers,
        json={"host_name": "web01", "content": XCCDF_RESULTS},
    )
    assert response.status_code == 201, response.text
    scan = response.json()
    assert scan["profile"] == (
        "xccdf_org.ssgproject.content_profile_cis_level1_server"
    )
    assert {item["result"] for item in scan["findings"]} == {"fail", "not_selected"}
