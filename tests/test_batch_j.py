import pytest

from primrep.batch_j import eligible, fresh


def test_fresh_panel():
    ids = [str(i) for i in range(320)]
    counts = {g:[3,7,11,17][int(g)%4] for g in ids}
    prior = [ids[i:i+64] for i in range(0,192,64)]
    queries = fresh(counts,*prior)
    assert len(set(queries)) == 64 and not set(queries).intersection(ids[:192])
    assert [counts[g] for g in queries] == [n for n in [3,7,11,17] for _ in range(16)]
    assert fresh(dict(reversed(list(counts.items()))),*prior)==queries
    with pytest.raises(ValueError):
        fresh(counts,prior[0],prior[0],prior[1])


def test_fixed_gate():
    good = dict(passed=True,hits=[10]*64)
    record = dict(prepared="p",calibration="j",results={"512":good})
    assert eligible(record,"p","j")==512
    for bad in (dict(calibration="i"),dict(prepared="old"),dict(results={"384":good}),
                dict(results={"512":dict(good,hits=[9]*64)}),
                dict(results={"512":dict(good,passed=False)})):
        with pytest.raises(ValueError):
            eligible(dict(record,**bad),"p","j")
