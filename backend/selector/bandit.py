"""Persistent epsilon-greedy selector and exact incremental reward update."""
import random
REWARDS={"effective":1.0,"unnecessary":-0.5,"ineffective":-0.5,"harmful":-1.0}
class EpsilonGreedy:
    def __init__(self, db, epsilon=0.1, feedback=True, seed=None): self.db=db; self.epsilon=epsilon; self.feedback=feedback; self.rng=random.Random(seed)
    def scores(self, failure_type):
        with self.db.connect() as c: rows=c.execute("SELECT action_type,q,n FROM bandit WHERE failure_type=?",(failure_type,)).fetchall()
        return {r["action_type"]:{"q":r["q"],"n":r["n"]} for r in rows}
    def choose(self, failure_type, allowed_actions):
        allowed=sorted(set(allowed_actions))
        if not allowed: raise ValueError("No allowed actions after policy/safety/capacity filtering")
        scores=self.scores(failure_type)
        if self.rng.random()<self.epsilon: return self.rng.choice(allowed)
        return max(allowed,key=lambda a:(scores.get(a,{"q":0})["q"],a))
    def update(self, failure_type, action_type, verdict):
        if not self.feedback: return
        if verdict not in REWARDS: raise ValueError(f"Unsupported verdict: {verdict}")
        with self.db.transaction() as c:
            row=c.execute("SELECT q,n FROM bandit WHERE failure_type=? AND action_type=?",(failure_type,action_type)).fetchone()
            q,n=(row["q"],row["n"]) if row else (0.0,0)
            n+=1; q=q+(REWARDS[verdict]-q)/n
            c.execute("INSERT INTO bandit(failure_type,action_type,q,n) VALUES(?,?,?,?) ON CONFLICT(failure_type,action_type) DO UPDATE SET q=excluded.q,n=excluded.n",(failure_type,action_type,q,n))
