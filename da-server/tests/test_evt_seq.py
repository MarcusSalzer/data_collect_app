from datetime import datetime, timedelta

from da_server.data_process.evt_seq import extract_sequences


def test_empty() -> None:
    seqs = extract_sequences([])
    assert seqs == []


def test_simple_uniform() -> None:
    N = 5
    t = datetime.now()
    L = timedelta(minutes=10)
    g = timedelta(minutes=3)

    rows = []
    for k in range(N):
        ts = t + k * (L + g)  # start to start
        rows.append((chr(97 + k), ts, ts + L))

    seqs = extract_sequences(rows, max_gap=timedelta(minutes=1))
    assert seqs == [[chr(97 + k)] for k in range(N)], "should get N of length 1"

    seqs = extract_sequences(rows, max_gap=timedelta(minutes=1), min_len=2)
    assert seqs == [], "should get nothing when min length"

    seqs = extract_sequences(rows, max_gap=timedelta(minutes=3))
    assert seqs == [[chr(97 + k) for k in range(N)]], "should get 1 of length N"
