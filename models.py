from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

class VoterStatus(Enum):
    REGISTERED = "registered"
    VOTED = "voted"

class ElectionStatus(Enum):
    NOT_STARTED = "not_started"
    OPEN = "open"
    CLOSED = "closed"

class UserRole(Enum):
    ADMIN = "admin"
    ECO = "eco"
    VOTER = "voter"

@dataclass
class Voter:
    voter_id: str
    name: str
    password: str
    age: int
    status: VoterStatus = VoterStatus.REGISTERED

    def is_eligible(self) -> bool:
        return self.age >= 18

    def has_voted(self) -> bool:
        return self.status == VoterStatus.VOTED

    def mark_voted(self):
        self.status = VoterStatus.VOTED

@dataclass
class Candidate:
    candidate_id: str
    name: str
    party: str
    vote_count: int = 0

    def increment_votes(self):
        self.vote_count += 1

    def get_details(self) -> dict:
        return {
            "candidate_id": self.candidate_id,
            "name": self.name,
            "party": self.party,
            "vote_count": self.vote_count
        }

@dataclass
class Election:
    title: str
    start_date: str
    end_date: str
    is_active: bool = True
    tie_rule: Optional[str] = None

    def get_status(self) -> ElectionStatus:
        today = datetime.now().strftime("%Y-%m-%d")
        if today < self.start_date:
            return ElectionStatus.NOT_STARTED
        if today > self.end_date:
            return ElectionStatus.CLOSED
        return ElectionStatus.OPEN

    def is_voting_open(self) -> bool:
        return self.get_status() == ElectionStatus.OPEN

@dataclass
class VoteRecord:
    voter_id: str
    candidate_id: str
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def save(self, cursor):
        cursor.execute(
            "INSERT INTO votes (voter_id, candidate_id, timestamp) VALUES (?, ?, ?)",
            (self.voter_id, self.candidate_id, self.timestamp)
        )

@dataclass
class User:
    username: str
    password: str
    role: UserRole

    def login(self, input_password: str) -> bool:
        return self.password == input_password
