from enum import Enum


class Severity(str, Enum):
    """4 níveis padrão da indústria (PagerDuty / SEV)."""

    SEV1 = "SEV1"  # outage total, money-bleeding
    SEV2 = "SEV2"  # degradação severa, parcial
    SEV3 = "SEV3"  # falha contornável
    SEV4 = "SEV4"  # incômodo, sem impacto cliente

    @property
    def label(self) -> str:
        return {
            "SEV1": "Critical",
            "SEV2": "High",
            "SEV3": "Medium",
            "SEV4": "Low",
        }[self.value]


class IncidentStatus(str, Enum):
    OPEN = "open"
    ANALYZING = "analyzing"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Category(str, Enum):
    WEBHOOK = "webhook"
    API = "api"
    AUTH = "auth"
    INTEGRATION = "integration"
    DATABASE = "database"
    QUEUE = "queue"
    INFRA = "infra"
    AUTOMATION = "automation"
    OTHER = "other"
