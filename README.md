# Online Voting System

A GUI-based Online Voting System built with Python, Tkinter, and SQLite.

## Design Rationale
- Modular architecture: each file has a single responsibility (Single Responsibility Principle)
- Service layer pattern: AuthService, VotingService, ElectionService, CandidateService
- Singleton pattern: DatabaseSingleton ensures one DB connection instance
- Model layer: Voter, Candidate, Election, VoteRecord dataclasses with enums

## How to Run
```
python main.py
```

## Project Structure
- `models.py`           → Voter, Candidate, Election, VoteRecord, User classes + Enums
- `database.py`         → SQLite setup, all 5 tables
- `auth.py`             → AuthService: voter registration and login
- `election_service.py` → ElectionService: voting window management
- `candidate_service.py`→ CandidateService: candidate management
- `voting_service.py`   → VotingService: cast vote, results, declare winner
- `singleton_db.py`     → Singleton design pattern for DB connection
- `test_voting.py`      → Unit tests (8 test cases)
- `main.py`             → Tkinter GUI

## Default Credentials
- Admin   : admin / admin123
- ECO     : eco / eco123

## Features
- Voter registration with age validation (18+)
- Election with start and end date (voting window)
- One vote per voter strictly enforced
- Transaction rollback on system failure (E3)
- Tie detection with admin tie-breaking rule (A2)
- Anonymous result view (voter identity protected)
- Concurrent voting via SQLite WAL mode
- Singleton design pattern applied

## OOPs Concepts
- Encapsulation: service classes hide DB logic
- Abstraction: GUI calls service layer only
- Inheritance: VotingApp inherits tk.Tk; Voter/Admin share User base
- Polymorphism: declare_winner() returns winner or tie based on data
