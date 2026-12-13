from backend.predictor.features import summarize_signal
def test_features():
 x=summarize_signal([(0,1),(10,3),(20,5)])
 assert x["mean"]==3 and x["maximum"]==5 and x["last"]==5 and abs(x["slope"]-0.2)<1e-9
def test_missing(): assert summarize_signal([])["last"] is None
