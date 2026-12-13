import pytest
from backend.recovery.safety import verify_context, SafetyError, authorize_mutation, enforce_action_budget
def test_wrong_context_blocked():
 with pytest.raises(SafetyError): verify_context("production",["kind-proactive-recovery"])
def test_mutation_fail_closed():
 with pytest.raises(SafetyError): authorize_mutation()
def test_fourth_action_blocked():
 from datetime import datetime,timezone,timedelta
 now=datetime.now(timezone.utc)
 with pytest.raises(SafetyError): enforce_action_budget([now-timedelta(seconds=1)]*3,now=now)
