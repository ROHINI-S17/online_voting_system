from database import get_connection
from models import Voter, VoterStatus, User, UserRole

class AuthService:
    """Handles all authentication operations for voters and admins."""

    @staticmethod
    def register_voter(voter_id: str, name: str, password: str, age: int):
        if not voter_id or not name or not password:
            return False, "All fields are required."
        if age is None or age < 18:
            return False, "Voter must be 18 or above to register."

        voter = Voter(voter_id=voter_id, name=name, password=password, age=age)
        if not voter.is_eligible():
            return False, "Voter is not eligible. Age must be 18 or above."

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO voters (voter_id, name, password, age, status) VALUES (?, ?, ?, ?, ?)",
                (voter.voter_id, voter.name, voter.password, voter.age, voter.status.value)
            )
            conn.commit()
            return True, "Voter registered successfully."
        except Exception:
            return False, "Voter ID already exists. Please use a unique Voter ID."
        finally:
            conn.close()

    @staticmethod
    def login_voter(voter_id: str, password: str):
        if not voter_id or not password:
            return False, "Voter ID and password are required."
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM voters WHERE voter_id=?", (voter_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return False, "E1: Voter ID not found. Invalid Voter ID."
        voter = Voter(
            voter_id=row["voter_id"],
            name=row["name"],
            password=row["password"],
            age=row["age"],
            status=VoterStatus(row["status"])
        )
        if not voter.login(password):
            return False, "Invalid password. Please try again."
        return True, voter

    @staticmethod
    def login_admin(username: str, password: str):
        if not username or not password:
            return False, "Username and password are required."
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admins WHERE username=? AND password=?", (username, password))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return False, "Invalid credentials."
        user = User(username=row["username"], password=row["password"], role=UserRole(row["role"]))
        return True, user
