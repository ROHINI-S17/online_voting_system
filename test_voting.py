from database import init_db
from auth import AuthService
from candidate_service import CandidateService
from election_service import ElectionService
from voting_service import VotingService
from datetime import datetime, timedelta

init_db()

today    = datetime.now().strftime("%Y-%m-%d")
tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")

def test_voter_registration_valid():
    result, msg = AuthService.register_voter("T001", "Test User", "pass", 25)
    assert result == True, f"Expected True, got: {msg}"
    print("PASS: test_voter_registration_valid")

def test_voter_registration_underage():
    result, msg = AuthService.register_voter("T002", "Minor User", "pass", 16)
    assert result == False
    assert "18" in msg
    print("PASS: test_voter_registration_underage")

def test_voter_registration_empty_fields():
    result, msg = AuthService.register_voter("", "Name", "pass", 20)
    assert result == False
    print("PASS: test_voter_registration_empty_fields")

def test_create_election():
    result, msg = ElectionService.create_election("Test Election", today, tomorrow)
    assert result == True
    print("PASS: test_create_election")

def test_add_candidate():
    result, msg = CandidateService.add_candidate("TC01", "Alice", "Party A")
    assert result == True
    print("PASS: test_add_candidate")

def test_cast_vote_success():
    result, msg = VotingService.cast_vote("T001", "TC01")
    assert result == True
    print("PASS: test_cast_vote_success")

def test_cast_vote_duplicate():
    result, msg = VotingService.cast_vote("T001", "TC01")
    assert result == False
    assert "E2" in msg
    print("PASS: test_cast_vote_duplicate")

def test_invalid_voter_id():
    ok, result = AuthService.login_voter("INVALID", "pass")
    assert ok == False
    assert "E1" in result
    print("PASS: test_invalid_voter_id")

if __name__ == "__main__":
    print("\n=== Running Unit Tests ===\n")
    test_voter_registration_valid()
    test_voter_registration_underage()
    test_voter_registration_empty_fields()
    test_create_election()
    test_add_candidate()
    test_cast_vote_success()
    test_cast_vote_duplicate()
    test_invalid_voter_id()
    print("\n=== All Tests Passed ===\n")
