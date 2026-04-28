from database import get_connection
from models import Candidate

class CandidateService:
    """Manages candidate registration and retrieval."""

    @staticmethod
    def add_candidate(candidate_id: str, name: str, party: str):
        if not candidate_id or not name or not party:
            return False, "All fields are required."
        candidate = Candidate(candidate_id=candidate_id, name=name, party=party)
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO candidates (candidate_id, name, party, vote_count) VALUES (?, ?, ?, ?)",
                (candidate.candidate_id, candidate.name, candidate.party, candidate.vote_count)
            )
            conn.commit()
            return True, f"Candidate '{name}' registered successfully."
        except Exception:
            return False, "Candidate ID already exists."
        finally:
            conn.close()

    @staticmethod
    def get_all_candidates():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM candidates ORDER BY name")
        rows = cursor.fetchall()
        conn.close()
        return [Candidate(
            candidate_id=r["candidate_id"],
            name=r["name"],
            party=r["party"],
            vote_count=r["vote_count"]
        ) for r in rows]

    @staticmethod
    def remove_candidate(candidate_id: str):
        if not candidate_id:
            return False, "Candidate ID is required."
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM candidates WHERE candidate_id=?", (candidate_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        if affected:
            return True, "Candidate removed successfully."
        return False, "Candidate ID not found."
