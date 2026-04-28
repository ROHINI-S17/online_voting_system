import tkinter as tk
from tkinter import ttk, messagebox
from database import init_db
from auth import AuthService
from candidate_service import CandidateService
from election_service import ElectionService
from voting_service import VotingService
from models import UserRole

BG      = "#f5f5f5"
WHITE   = "#ffffff"
PRIMARY = "#2c3e50"
SUCCESS = "#27ae60"
ERROR   = "#e74c3c"
GRAY    = "#7f8c8d"
FONT    = ("Segoe UI", 10)
FONT_B  = ("Segoe UI", 10, "bold")
FONT_H  = ("Segoe UI", 14, "bold")
FONT_T  = ("Segoe UI", 18, "bold")

def makeButton(parent, text, command, bg=PRIMARY, width=18):
    return tk.Button(parent, text=text, command=command,
                     bg=bg, fg=WHITE, font=FONT_B, relief="flat",
                     cursor="hand2", activebackground="#1a252f",
                     activeforeground=WHITE, padx=10, pady=6, width=width)

def makeEntry(parent, show=None, width=28):
    e = tk.Entry(parent, font=FONT, relief="solid", bd=1, width=width)
    if show:
        e.config(show=show)
    return e

def makeLabel(parent, text, font=FONT, fg=PRIMARY, bg=WHITE):
    return tk.Label(parent, text=text, font=font, bg=bg, fg=fg, anchor="w")

def makeCard(parent):
    return tk.Frame(parent, bg=WHITE, relief="solid", bd=1)

def makeStatus(parent):
    return tk.Label(parent, text="", font=FONT, bg=WHITE, wraplength=360)

class VotingApp(tk.Tk):
    """
    Main GUI application class.
    Inherits from tk.Tk (Inheritance).
    Each screen method demonstrates abstraction — UI calls service layer only.
    """

    def __init__(self):
        super().__init__()
        self.title("Online Voting System")
        self.geometry("520x580")
        self.resizable(False, False)
        self.configure(bg=BG)
        self._currentUser = None
        init_db()
        self.showMainMenu()

    def clearScreen(self):
        for widget in self.winfo_children():
            widget.destroy()

    def showHeader(self, subtitle=""):
        tk.Label(self, text="Online Voting System",
                 font=FONT_T, bg=PRIMARY, fg=WHITE, pady=14).pack(fill="x")
        if subtitle:
            tk.Label(self, text=subtitle,
                     font=FONT_H, bg=BG, fg=PRIMARY, pady=6).pack()

    def showMainMenu(self):
        self.clearScreen()
        self._currentUser = None
        tk.Label(self, text="Online Voting System",
                 font=FONT_T, bg=PRIMARY, fg=WHITE, pady=20).pack(fill="x")
        tk.Label(self, text="Select your role to continue",
                 font=FONT, bg=BG, fg=GRAY, pady=6).pack()
        frame = tk.Frame(self, bg=BG, pady=30)
        frame.pack()
        makeButton(frame, "Admin Panel",                   self.showAdminLogin,  width=28).pack(pady=8)
        makeButton(frame, "Voter Portal",                  self.showVoterPortal, width=28).pack(pady=8)
        makeButton(frame, "Election Commission Officer",   self.showEcoLogin,    width=28).pack(pady=8)
        tk.Label(self, text="Default: admin/admin123  |  eco/eco123",
                 font=("Segoe UI", 8), bg=BG, fg="#bdc3c7").pack(side="bottom", pady=6)

    def showAdminLogin(self):
        self.clearScreen()
        self.showHeader("Admin Login")
        card = makeCard(self)
        card.pack(padx=40, pady=12, fill="x")

        makeLabel(card, "Username").grid(row=0, column=0, padx=16, pady=8, sticky="w")
        usernameEntry = makeEntry(card)
        usernameEntry.grid(row=0, column=1, padx=16, pady=8)

        makeLabel(card, "Password").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        passwordEntry = makeEntry(card, show="*")
        passwordEntry.grid(row=1, column=1, padx=16, pady=8)

        statusLabel = makeStatus(card)
        statusLabel.grid(row=2, column=0, columnspan=2, padx=16, pady=4)

        def doLogin():
            ok, result = AuthService.login_admin(
                usernameEntry.get().strip(),
                passwordEntry.get().strip()
            )
            if ok:
                self._currentUser = result
                self.showAdminPanel()
            else:
                statusLabel.config(text=result, fg=ERROR)

        btnFrame = tk.Frame(self, bg=BG)
        btnFrame.pack(pady=8)
        makeButton(btnFrame, "Login", doLogin, width=14).pack(side="left", padx=6)
        makeButton(btnFrame, "Back",  self.showMainMenu, bg=GRAY, width=14).pack(side="left", padx=6)

    def showAdminPanel(self):
        self.clearScreen()
        self.showHeader("Admin Panel")
        frame = tk.Frame(self, bg=BG, pady=8)
        frame.pack()
        actions = [
            ("Create Election",     self.showCreateElection),
            ("Add Candidate",       self.showAddCandidate),
            ("Remove Candidate",    self.showRemoveCandidate),
            ("View Candidates",     self.showCandidatesTable),
            ("View Voters",         self.showVotersTable),
            ("View Results",        self.showResults),
            ("Declare Winner",      self.showDeclareWinner),
            ("Close Election",      self.doCloseElection),
        ]
        for i, (text, cmd) in enumerate(actions):
            row, col = divmod(i, 2)
            makeButton(frame, text, cmd, width=20).grid(row=row, column=col, padx=8, pady=5)
        makeButton(self, "Logout", self.showMainMenu, bg=GRAY, width=14).pack(pady=8)

    def showCreateElection(self):
        self.clearScreen()
        self.showHeader("Create Election")
        card = makeCard(self)
        card.pack(padx=40, pady=12, fill="x")

        makeLabel(card, "Title").grid(row=0, column=0, padx=16, pady=8, sticky="w")
        titleEntry = makeEntry(card)
        titleEntry.grid(row=0, column=1, padx=16, pady=8)

        makeLabel(card, "Start Date (YYYY-MM-DD)").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        startEntry = makeEntry(card)
        startEntry.grid(row=1, column=1, padx=16, pady=8)

        makeLabel(card, "End Date   (YYYY-MM-DD)").grid(row=2, column=0, padx=16, pady=8, sticky="w")
        endEntry = makeEntry(card)
        endEntry.grid(row=2, column=1, padx=16, pady=8)

        statusLabel = makeStatus(card)
        statusLabel.grid(row=3, column=0, columnspan=2, padx=16, pady=4)

        def doCreate():
            ok, msg = ElectionService.create_election(
                titleEntry.get().strip(),
                startEntry.get().strip(),
                endEntry.get().strip()
            )
            statusLabel.config(text=msg, fg=SUCCESS if ok else ERROR)

        btnFrame = tk.Frame(self, bg=BG)
        btnFrame.pack(pady=8)
        makeButton(btnFrame, "Create", doCreate,            width=14).pack(side="left", padx=6)
        makeButton(btnFrame, "Back",   self.showAdminPanel, bg=GRAY, width=14).pack(side="left", padx=6)

    def showAddCandidate(self):
        self.clearScreen()
        self.showHeader("Add Candidate")
        card = makeCard(self)
        card.pack(padx=40, pady=12, fill="x")

        labels  = ["Candidate ID", "Full Name", "Party"]
        entries = []
        for i, labelText in enumerate(labels):
            makeLabel(card, labelText).grid(row=i, column=0, padx=16, pady=8, sticky="w")
            entry = makeEntry(card)
            entry.grid(row=i, column=1, padx=16, pady=8)
            entries.append(entry)

        statusLabel = makeStatus(card)
        statusLabel.grid(row=len(labels), column=0, columnspan=2, padx=16, pady=4)

        def doAdd():
            values = [e.get().strip() for e in entries]
            ok, msg = CandidateService.add_candidate(*values)
            statusLabel.config(text=msg, fg=SUCCESS if ok else ERROR)
            if ok:
                for e in entries:
                    e.delete(0, "end")

        btnFrame = tk.Frame(self, bg=BG)
        btnFrame.pack(pady=8)
        makeButton(btnFrame, "Add",  doAdd,              width=14).pack(side="left", padx=6)
        makeButton(btnFrame, "Back", self.showAdminPanel, bg=GRAY, width=14).pack(side="left", padx=6)

    def showRemoveCandidate(self):
        self.clearScreen()
        self.showHeader("Remove Candidate")
        card = makeCard(self)
        card.pack(padx=40, pady=20, fill="x")

        makeLabel(card, "Candidate ID").grid(row=0, column=0, padx=16, pady=12, sticky="w")
        cidEntry = makeEntry(card)
        cidEntry.grid(row=0, column=1, padx=16, pady=12)

        statusLabel = makeStatus(card)
        statusLabel.grid(row=1, column=0, columnspan=2, padx=16, pady=4)

        def doRemove():
            ok, msg = CandidateService.remove_candidate(cidEntry.get().strip())
            statusLabel.config(text=msg, fg=SUCCESS if ok else ERROR)

        btnFrame = tk.Frame(self, bg=BG)
        btnFrame.pack(pady=8)
        makeButton(btnFrame, "Remove", doRemove, bg=ERROR, width=14).pack(side="left", padx=6)
        makeButton(btnFrame, "Back", self.showAdminPanel, bg=GRAY, width=14).pack(side="left", padx=6)

    def showCandidatesTable(self):
        self.clearScreen()
        self.showHeader("All Candidates")
        cols = ("ID", "Name", "Party")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=160, anchor="center")
        for c in CandidateService.get_all_candidates():
            tree.insert("", "end", values=(c.candidate_id, c.name, c.party))
        tree.pack(padx=20, pady=10, fill="x")
        makeButton(self, "Back", self.showAdminPanel, bg=GRAY, width=14).pack(pady=8)

    def showVotersTable(self):
        self.clearScreen()
        self.showHeader("All Voters")
        voters = VotingService.get_all_voters()
        cols = ("Voter ID", "Name", "Age", "Status")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        for v in voters:
            tree.insert("", "end", values=(v["voter_id"], v["name"], v["age"], v["status"].upper()))
        tree.pack(padx=20, pady=10, fill="x")
        tk.Label(self, text="Voter passwords are never displayed.",
                 font=("Segoe UI", 8), bg=BG, fg=GRAY).pack()
        makeButton(self, "Back", self.showAdminPanel, bg=GRAY, width=14).pack(pady=8)

    def showResults(self):
        self.clearScreen()
        self.showHeader("Election Results")
        results = VotingService.get_results()
        totalVotes = sum(c.vote_count for c in results)
        tk.Label(self, text=f"Total votes cast: {totalVotes}",
                 font=FONT_B, bg=BG, fg=PRIMARY).pack(pady=4)
        cols = ("Rank", "Candidate", "Party", "Votes", "%")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=8)
        widths = [50, 160, 150, 60, 60]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        for i, c in enumerate(results, 1):
            pct = f"{c.vote_count/totalVotes*100:.1f}%" if totalVotes > 0 else "0%"
            tree.insert("", "end", values=(i, c.name, c.party, c.vote_count, pct))
        tree.pack(padx=20, pady=8, fill="x")
        tk.Label(self, text="Voter identities are anonymous in this view.",
                 font=("Segoe UI", 8), bg=BG, fg=GRAY).pack()
        makeButton(self, "Back", self.showAdminPanel, bg=GRAY, width=14).pack(pady=8)

    def showDeclareWinner(self):
        self.clearScreen()
        self.showHeader("Declare Winner")
        winner, tied, msg = VotingService.declare_winner()
        card = makeCard(self)
        card.pack(padx=40, pady=16, fill="x")
        tk.Label(card, text=msg, font=FONT_B, bg=WHITE,
                 fg=PRIMARY, wraplength=400, pady=10).pack(padx=16)
        if winner:
            tk.Label(card, text=f"Winner : {winner.name}",  font=FONT_B, bg=WHITE, fg=SUCCESS).pack(padx=16, pady=2)
            tk.Label(card, text=f"Party  : {winner.party}", font=FONT,   bg=WHITE, fg=PRIMARY).pack(padx=16, pady=2)
            tk.Label(card, text=f"Votes  : {winner.vote_count}", font=FONT, bg=WHITE, fg=PRIMARY).pack(padx=16, pady=6)
        if tied:
            tk.Label(card, text="Tied candidates:", font=FONT_B, bg=WHITE, fg=ERROR).pack(padx=16, pady=4)
            for t in tied:
                tk.Label(card, text=f"  {t.name} ({t.party}) — {t.vote_count} votes",
                         font=FONT, bg=WHITE, fg=PRIMARY).pack(padx=16)
            makeLabel(card, "Enter tie-breaking rule:").pack(padx=16, pady=8, anchor="w")
            ruleEntry = makeEntry(card)
            ruleEntry.pack(padx=16, pady=4)
            statusLabel = makeStatus(card)
            statusLabel.pack(padx=16)
            def saveRule():
                ok, ruleMsg = ElectionService.set_tie_rule(ruleEntry.get().strip())
                statusLabel.config(text=ruleMsg, fg=SUCCESS if ok else ERROR)
            makeButton(card, "Save Rule", saveRule, width=14).pack(pady=8)
        makeButton(self, "Back", self.showAdminPanel, bg=GRAY, width=14).pack(pady=8)

    def doCloseElection(self):
        if messagebox.askyesno("Close Election", "Are you sure you want to close the election?"):
            ok, msg = ElectionService.close_election()
            messagebox.showinfo("Result", msg)

    def showVoterPortal(self):
        self.clearScreen()
        self.showHeader("Voter Portal")
        frame = tk.Frame(self, bg=BG, pady=40)
        frame.pack()
        makeButton(frame, "Register as Voter",   self.showVoterRegister, width=26).pack(pady=10)
        makeButton(frame, "Login and Cast Vote",  self.showVoterLogin,    width=26).pack(pady=10)
        makeButton(frame, "Back",                 self.showMainMenu, bg=GRAY, width=26).pack(pady=10)

    def showVoterRegister(self):
        self.clearScreen()
        self.showHeader("Voter Registration")
        card = makeCard(self)
        card.pack(padx=40, pady=12, fill="x")

        fields  = [("Voter ID", False), ("Full Name", False), ("Password", True), ("Age", False)]
        entries = []
        for i, (labelText, isPassword) in enumerate(fields):
            makeLabel(card, labelText).grid(row=i, column=0, padx=16, pady=8, sticky="w")
            entry = makeEntry(card, show="*" if isPassword else None)
            entry.grid(row=i, column=1, padx=16, pady=8)
            entries.append(entry)

        statusLabel = makeStatus(card)
        statusLabel.grid(row=len(fields), column=0, columnspan=2, padx=16, pady=4)

        def doRegister():
            voterId, name, password, ageStr = [e.get().strip() for e in entries]
            try:
                age = int(ageStr)
            except ValueError:
                statusLabel.config(text="Age must be a valid number.", fg=ERROR)
                return
            ok, msg = AuthService.register_voter(voterId, name, password, age)
            statusLabel.config(text=msg, fg=SUCCESS if ok else ERROR)

        btnFrame = tk.Frame(self, bg=BG)
        btnFrame.pack(pady=8)
        makeButton(btnFrame, "Register", doRegister,           width=14).pack(side="left", padx=6)
        makeButton(btnFrame, "Back",     self.showVoterPortal, bg=GRAY, width=14).pack(side="left", padx=6)

    def showVoterLogin(self):
        self.clearScreen()
        openOk, openMsg = ElectionService.is_voting_open()
        election = ElectionService.get_active_election()
        self.showHeader("Voter Login")

        if election:
            tk.Label(self, text=f"{election.title}  |  {election.start_date} to {election.end_date}",
                     font=("Segoe UI", 9), bg=BG, fg=GRAY).pack()

        if not openOk:
            card = makeCard(self)
            card.pack(padx=40, pady=20, fill="x")
            tk.Label(card, text=openMsg, font=FONT_B, bg=WHITE,
                     fg=ERROR, wraplength=380, pady=20).pack(padx=16)
            makeButton(self, "Back", self.showVoterPortal, bg=GRAY, width=14).pack(pady=10)
            return

        card = makeCard(self)
        card.pack(padx=40, pady=12, fill="x")

        makeLabel(card, "Voter ID").grid(row=0, column=0, padx=16, pady=8, sticky="w")
        voterIdEntry = makeEntry(card)
        voterIdEntry.grid(row=0, column=1, padx=16, pady=8)

        makeLabel(card, "Password").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        passwordEntry = makeEntry(card, show="*")
        passwordEntry.grid(row=1, column=1, padx=16, pady=8)

        statusLabel = makeStatus(card)
        statusLabel.grid(row=2, column=0, columnspan=2, padx=16, pady=4)

        def doLogin():
            ok, result = AuthService.login_voter(
                voterIdEntry.get().strip(),
                passwordEntry.get().strip()
            )
            if not ok:
                statusLabel.config(text=result, fg=ERROR)
            elif result.has_voted():
                statusLabel.config(text="E2: You have already voted!", fg=ERROR)
            else:
                self.showCastVote(result)

        btnFrame = tk.Frame(self, bg=BG)
        btnFrame.pack(pady=8)
        makeButton(btnFrame, "Login", doLogin,             width=14).pack(side="left", padx=6)
        makeButton(btnFrame, "Back",  self.showVoterPortal, bg=GRAY, width=14).pack(side="left", padx=6)

    def showCastVote(self, voter):
        self.clearScreen()
        self.showHeader(f"Welcome, {voter.name}!")
        tk.Label(self, text="Select a candidate and cast your vote",
                 font=FONT, bg=BG, fg=GRAY).pack(pady=4)

        candidates = CandidateService.get_all_candidates()
        if not candidates:
            tk.Label(self, text="No candidates registered yet.",
                     font=FONT_B, bg=BG, fg=ERROR).pack(pady=20)
            makeButton(self, "Back", self.showVoterPortal, bg=GRAY, width=14).pack()
            return

        cols = ("Candidate ID", "Name", "Party")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=6, selectmode="browse")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=160, anchor="center")
        for c in candidates:
            tree.insert("", "end", values=(c.candidate_id, c.name, c.party))
        tree.pack(padx=20, pady=8, fill="x")

        statusLabel = tk.Label(self, text="", font=FONT_B, bg=BG, wraplength=400)
        statusLabel.pack(pady=4)

        def doCastVote():
            selected = tree.selection()
            if not selected:
                statusLabel.config(text="Please select a candidate first.", fg=ERROR)
                return
            candidateId = str(tree.item(selected[0])["values"][0])
            candidateName = tree.item(selected[0])["values"][1]
            if not messagebox.askyesno("Confirm Vote", f"Confirm your vote for:\n\n{candidateName}?"):
                return
            ok, msg = VotingService.cast_vote(voter.voter_id, candidateId)
            statusLabel.config(text=msg, fg=SUCCESS if ok else ERROR)
            if ok:
                voteButton.config(state="disabled")

        voteButton = makeButton(self, "Cast Vote", doCastVote, bg=SUCCESS, width=16)
        voteButton.pack(pady=6)
        makeButton(self, "Back", self.showVoterPortal, bg=GRAY, width=16).pack(pady=4)

    def showEcoLogin(self):
        self.clearScreen()
        self.showHeader("ECO Login")
        card = makeCard(self)
        card.pack(padx=40, pady=20, fill="x")

        makeLabel(card, "Username").grid(row=0, column=0, padx=16, pady=8, sticky="w")
        usernameEntry = makeEntry(card)
        usernameEntry.grid(row=0, column=1, padx=16, pady=8)

        makeLabel(card, "Password").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        passwordEntry = makeEntry(card, show="*")
        passwordEntry.grid(row=1, column=1, padx=16, pady=8)

        statusLabel = makeStatus(card)
        statusLabel.grid(row=2, column=0, columnspan=2, padx=16, pady=4)

        def doLogin():
            ok, result = AuthService.login_admin(
                usernameEntry.get().strip(),
                passwordEntry.get().strip()
            )
            if ok:
                self._currentUser = result
                self.showEcoPanel()
            else:
                statusLabel.config(text=result, fg=ERROR)

        btnFrame = tk.Frame(self, bg=BG)
        btnFrame.pack(pady=8)
        makeButton(btnFrame, "Login", doLogin,          width=14).pack(side="left", padx=6)
        makeButton(btnFrame, "Back",  self.showMainMenu, bg=GRAY, width=14).pack(side="left", padx=6)

    def showEcoPanel(self):
        self.clearScreen()
        self.showHeader("ECO Panel")
        election = ElectionService.get_active_election()
        if election:
            status = election.get_status().value.replace("_", " ").upper()
            tk.Label(self, text=f"{election.title}  |  {status}",
                     font=FONT_B, bg=BG, fg=PRIMARY).pack(pady=4)
        frame = tk.Frame(self, bg=BG, pady=16)
        frame.pack()
        makeButton(frame, "View Results",   self.showEcoResults,       width=24).pack(pady=8)
        makeButton(frame, "Declare Winner", self.showDeclareWinnerEco,  width=24).pack(pady=8)
        makeButton(frame, "Close Election", self.doCloseElection,       width=24).pack(pady=8)
        makeButton(self,  "Logout",         self.showMainMenu, bg=GRAY, width=14).pack(pady=10)

    def showEcoResults(self):
        self.clearScreen()
        self.showHeader("Election Results")
        results    = VotingService.get_results()
        totalVotes = sum(c.vote_count for c in results)
        tk.Label(self, text=f"Total votes cast: {totalVotes}",
                 font=FONT_B, bg=BG, fg=PRIMARY).pack(pady=4)
        cols = ("Rank", "Candidate", "Party", "Votes", "%")
        tree = ttk.Treeview(self, columns=cols, show="headings", height=8)
        widths = [50, 160, 150, 60, 60]
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        for i, c in enumerate(results, 1):
            pct = f"{c.vote_count/totalVotes*100:.1f}%" if totalVotes > 0 else "0%"
            tree.insert("", "end", values=(i, c.name, c.party, c.vote_count, pct))
        tree.pack(padx=20, pady=8, fill="x")
        tk.Label(self, text="Voter identities are anonymous.",
                 font=("Segoe UI", 8), bg=BG, fg=GRAY).pack()
        makeButton(self, "Back", self.showEcoPanel, bg=GRAY, width=14).pack(pady=8)

    def showDeclareWinnerEco(self):
        self.clearScreen()
        self.showHeader("Declare Winner")
        winner, tied, msg = VotingService.declare_winner()
        card = makeCard(self)
        card.pack(padx=40, pady=16, fill="x")
        tk.Label(card, text=msg, font=FONT_B, bg=WHITE,
                 fg=PRIMARY, wraplength=400, pady=10).pack(padx=16)
        if winner:
            tk.Label(card, text=f"Winner : {winner.name}",      font=FONT_B, bg=WHITE, fg=SUCCESS).pack(padx=16, pady=2)
            tk.Label(card, text=f"Party  : {winner.party}",     font=FONT,   bg=WHITE, fg=PRIMARY).pack(padx=16, pady=2)
            tk.Label(card, text=f"Votes  : {winner.vote_count}",font=FONT,   bg=WHITE, fg=PRIMARY).pack(padx=16, pady=6)
        if tied:
            tk.Label(card, text="Tie! Enter tie-breaking rule:",
                     font=FONT_B, bg=WHITE, fg=ERROR).pack(padx=16, pady=4)
            ruleEntry = makeEntry(card)
            ruleEntry.pack(padx=16, pady=4)
            statusLabel = makeStatus(card)
            statusLabel.pack(padx=16)
            def saveRule():
                ok, ruleMsg = ElectionService.set_tie_rule(ruleEntry.get().strip())
                statusLabel.config(text=ruleMsg, fg=SUCCESS if ok else ERROR)
            makeButton(card, "Save Rule", saveRule, width=14).pack(pady=8)
        makeButton(self, "Back", self.showEcoPanel, bg=GRAY, width=14).pack(pady=8)


if __name__ == "__main__":
    app = VotingApp()
    app.mainloop()
