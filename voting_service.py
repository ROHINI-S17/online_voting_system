from database import get_connection
from models import VoteRecord, Candidate
from election_service import ElectionService

class VotingService:
    """Handles vote casting, result calculation, and winner declaration."""

    @staticmethod
    def cast_vote(voter_id: str, candidate_id: str):
        open_ok, open_msg = ElectionService.is_voting_open()
        if not open_ok:
            return False, open_msg

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT status FROM voters WHERE voter_id=?", (voter_id,))
            voter_row = cursor.fetchone()
            if not voter_row:
                return False, "E1: Voter ID not found."
            if voter_row["status"] == "voted":
                return False, "E2: You have already voted. Duplicate voting is not allowed."

            cursor.execute("SELECT * FROM candidates WHERE candidate_id=?", (candidate_id,))
            candidate_row = cursor.fetchone()
            if not candidate_row:
                return False, "Candidate not found. Please select a valid candidate."

            conn.execute("BEGIN")

            vote = VoteRecord(voter_id=voter_id, candidate_id=candidate_id)
            vote.save(cursor)

            candidate = Candidate(
                candidate_id=candidate_row["candidate_id"],
                name=candidate_row["name"],
                party=candidate_row["party"],
                vote_count=candidate_row["vote_count"]
            )
            candidate.increment_votes()

            cursor.execute(
                "UPDATE candidates SET vote_count=? WHERE candidate_id=?",
                (candidate.vote_count, candidate_id)
            )
            cursor.execute(
                "UPDATE voters SET status='voted' WHERE voter_id=?",
                (voter_id,)
            )
            conn.commit()
            return True, f"Vote cast successfully for {candidate.name}!"

        except Exception as e:
            conn.rollback()
            return False, f"E3: System error. Transaction rolled back. Please retry. ({e})"
        finally:
            conn.close()

    @staticmethod
    def get_results():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM candidates ORDER BY vote_count DESC")
        rows = cursor.fetchall()
        conn.close()
        return [Candidate(
            candidate_id=r["candidate_id"],
            name=r["name"],
            party=r["party"],
            vote_count=r["vote_count"]
        ) for r in rows]

    @staticmethod
    def declare_winner():
        results = VotingService.get_results()
        if not results:
            return None, None, "No candidates found."
        total = sum(c.vote_count for c in results)
        if total == 0:
            return None, None, "No votes cast yet."
        top = results[0]
        tied = [c for c in results if c.vote_count == top.vote_count]
        if len(tied) > 1:
            names = ", ".join(c.name for c in tied)
            return None, tied, f"A2: Tie detected between: {names}. Admin must set tie-breaking rule."
        return top, None, "Winner declared successfully."

    @staticmethod
    def get_all_voters():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT voter_id, name, age, status FROM voters")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]
