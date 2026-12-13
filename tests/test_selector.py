from backend.storage.db import Database
from backend.selector.bandit import EpsilonGreedy
def test_exact_q_update(tmp_path):
 db=Database(str(tmp_path/"x.db")); b=EpsilonGreedy(db,epsilon=0,feedback=True,seed=1)
 b.update("cpu","scale_out","effective"); assert b.scores("cpu")["scale_out"]=={"q":1.0,"n":1}
 b.update("cpu","scale_out","harmful"); assert b.scores("cpu")["scale_out"]=={"q":0.0,"n":2}
def test_filter_and_empty(tmp_path):
 b=EpsilonGreedy(Database(str(tmp_path/"x.db")),epsilon=0,seed=2)
 assert b.choose("cpu",["safe"])=="safe"
 try: b.choose("cpu",[])
 except ValueError: pass
 else: assert False
