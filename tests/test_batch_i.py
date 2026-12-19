import numpy as np
import pytest

from primrep.retrieval.batch_i import choose, eligible, score
from primrep.retrieval.cache_i import check_values
from primrep.retrieval.geometry import shortlist
from primrep.retrieval.gate import rank


def test_selection_and_freeze():
    rows = {str(k): dict(passed=k>256) for k in (256,384,512)}
    assert choose(rows)==384
    cal = dict(results=rows,selected=384,prepared="p",projected=1800)
    conf = dict(results={"384":dict(passed=True)},prepared="p",calibration="c")
    assert eligible(cal,"p",conf,"c")==384
    for bad in (dict(prepared="q"),dict(calibration="wrong"),dict(results=rows),
                dict(results={"384":dict(passed=False)})):
        with pytest.raises(ValueError):
            eligible(cal,"p",{**conf,**bad},"c")
    for bad in (dict(selected=512),dict(projected=1801),dict(prepared="other")):
        with pytest.raises(ValueError):
            eligible({**cal,**bad},"p")
    for r in rows.values():
        r["passed"]=False
    assert choose(rows) is None
    with pytest.raises(ValueError):
        eligible(cal,"p")


def test_stable_prefixes():
    x = np.zeros((515,3))
    ids,d = shortlist(x,512,17)
    for length in (256,384,512):
        assert np.array_equal(ids[:,:length],shortlist(x,length,33)[0][:,:length])
        assert not np.any(ids[:,:length]==np.arange(515)[:,None])
    gold = rank(ids,d)[0][:64]
    a = np.ones((64,10))
    r = score(gold,a,gold,a,[887,1003,915,145])
    assert r["recovered"]==640 and r["relative"]==[0,0,0]
    with pytest.raises(ValueError):
        score(gold,a,gold,a*.9,[1]*4)


@pytest.mark.parametrize("x",[0,1e-12,-1,np.nan,np.inf])
def test_stop(x):
    with pytest.raises(ValueError):
        check_values(np.array([x]),np.ones(1))
