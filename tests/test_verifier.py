from backend.verifier.engine import classify, slo_holds
def test_four_verdicts():
 assert classify(True,5,1,False,True).verdict=="effective"
 assert classify(True,1,1,False,False).verdict=="unnecessary"
 assert classify(False,5,5,False,True).verdict=="ineffective"
 assert classify(True,1,3,False,False).verdict=="harmful"
def test_harmful_priority(): assert classify(True,0,0,True,False).verdict=="harmful"
def test_unknown_is_not_healthy(): assert classify(None,None,None).verdict=="ambiguous"
def test_slo_every_sample():
 assert slo_holds([{"p95_ms":100,"error_rate":0.001},{"p95_ms":201,"error_rate":0}],100) is False
 assert slo_holds([{"p95_ms":100,"error_rate":None}],100) is None
