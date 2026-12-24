from types import SimpleNamespace

from lumencad.entitlements import Plan
from lumencad.project_store import UserProjectStore


class BillingQuery:
    def __init__(self, rows=None, error=None):
        self.rows = rows or []
        self.error = error
        self.filters = []

    def select(self, fields):
        return self

    def eq(self, key, value):
        self.filters.append((key, value))
        return self

    def limit(self, count):
        return self

    def execute(self):
        if self.error:
            raise self.error
        return SimpleNamespace(data=self.rows)


class BillingClient:
    def __init__(self, rows=None, error=None):
        self.query = BillingQuery(rows, error)

    def table(self, name):
        assert name == "billing_subscriptions"
        return self.query


def store(rows=None, error=None):
    return UserProjectStore(
        BillingClient(rows, error),
        SimpleNamespace(subject="account-123"),
    )


def test_active_project_subscription_unlocks_project_features():
    entitlement = store([{"plan": "project", "status": "active"}]).get_entitlement()
    assert entitlement.account_id == "account-123"
    assert entitlement.plan is Plan.PROJECT
    assert entitlement.active is True


def test_trialing_studio_subscription_unlocks_studio_plan():
    entitlement = store([{"plan": "studio", "status": "trialing"}]).get_entitlement()
    assert entitlement.plan is Plan.STUDIO


def test_past_due_subscription_falls_back_to_free():
    entitlement = store([{"plan": "studio", "status": "past_due"}]).get_entitlement()
    assert entitlement.plan is Plan.FREE


def test_missing_subscription_falls_back_to_free():
    entitlement = store().get_entitlement()
    assert entitlement.plan is Plan.FREE


def test_billing_database_failure_fails_closed_to_free():
    entitlement = store(error=RuntimeError("database unavailable")).get_entitlement()
    assert entitlement.plan is Plan.FREE
