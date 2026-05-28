from app.domain.entities import Incident
from app.domain.value_objects import Category, IncidentStatus, Severity


def test_incident_new_defaults_to_open():
    incident = Incident.new(
        title="Webhook down",
        description="Webhook returning 504",
        reporter="alice@airp.dev",
    )
    assert incident.status == IncidentStatus.OPEN
    assert incident.severity == Severity.SEV3
    assert incident.category == Category.OTHER
    assert incident.duration_minutes is None


def test_severity_labels():
    assert Severity.SEV1.label == "Critical"
    assert Severity.SEV2.label == "High"
    assert Severity.SEV3.label == "Medium"
    assert Severity.SEV4.label == "Low"
