from database import get_connection
from models import Election, ElectionStatus
from datetime import datetime

class ElectionService:
    """Manages election creation, status, and voting window."""

    @staticmethod
    def create_election(title: str, start_date: str, end_date: str):
        if not title or not start_date or not end_date:
            return False, "All fields are required."
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end   = datetime.strptime(end_date,   "%Y-%m-%d")
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD."
        if end <= start:
            return False, "End date must be after start date."

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO election (title, start_date, end_date) VALUES (?, ?, ?)",
                (title, start_date, end_date)
            )
            conn.commit()
            return True, f"Election '{title}' created successfully."
        except Exception as e:
            return False, f"Error: {e}"
        finally:
            conn.close()

    @staticmethod
    def get_active_election():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM election WHERE is_active=1 ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        if not row:
            return None
        return Election(
            title=row["title"],
            start_date=row["start_date"],
            end_date=row["end_date"],
            is_active=bool(row["is_active"]),
            tie_rule=row["tie_rule"]
        )

    @staticmethod
    def is_voting_open():
        election = ElectionService.get_active_election()
        if not election:
            return False, "No active election found."
        status = election.get_status()
        if status == ElectionStatus.NOT_STARTED:
            return False, f"Voting has not started yet. Opens on {election.start_date}."
        if status == ElectionStatus.CLOSED:
            return False, f"A1: Voting closed. Deadline was {election.end_date}."
        return True, "Voting is open."

    @staticmethod
    def close_election():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE election SET is_active=0")
        conn.commit()
        conn.close()
        return True, "Election closed successfully."

    @staticmethod
    def set_tie_rule(rule: str):
        if not rule:
            return False, "Tie-breaking rule cannot be empty."
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE election SET tie_rule=? WHERE is_active=1", (rule,))
        conn.commit()
        conn.close()
        return True, f"Tie-breaking rule set: {rule}"
