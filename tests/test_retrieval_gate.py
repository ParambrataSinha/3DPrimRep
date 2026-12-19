import numpy as np
import pytest

from primrep.retrieval.gate import rank, assess, overlaps
from primrep.retrieval.pairs import cached, commit, keys, Cache
from primrep.retrieval.prepare import store_array, read_features, profile
from primrep.batch_d import save


def test_rank_uses_group_id():
    ids = np.arange(11)[::-1][None,:]
    d = np.ones_like(ids,dtype=float)
    d[0,0] = 0
    best, distances, ties = rank(ids,d)
    assert best.tolist() == [[10,*range(9)]] and distances[0,0] == 0 and ties[0]
    assert overlaps(best,np.arange(10)[None,:]) == [9]


def test_gates_independent():
    size = [887,1003,915,145]
    hits = np.array([8]*16+[10]*48)
    assert assess(hits,size)["mean"] == .95 and not assess(hits,size)["passed"]
    hits = [9]*8+[10]*8
    assert assess(hits*4,size)["passed"]
    assert not assess(hits*3+[9]+hits[1:-1]+[9],size)["passed"]
    assert not assess(([7,7]+[10]*14)*4,size)["passed"]
    assert assess([7,7]+[10]*62,size)["passed"]


def test_pair_chunks_and_wrong_pool(tmp_path):
    assert keys(1,2,10) == keys(2,1,10)
    v = np.arange(12,dtype="<f8")
    assert cached(tmp_path,0,12) is None
    commit(tmp_path,0,v)
    assert np.array_equal(cached(tmp_path,0,12), v)
    next(tmp_path.glob("*.bin")).write_bytes(b"damaged")
    with pytest.raises(ValueError):
        cached(tmp_path,0,12)
    Cache(tmp_path,{"pool":"a"},1)
    with pytest.raises(ValueError):
        Cache(tmp_path,{"pool":"b"},1)


def test_wrong_manifest_and_cache(tmp_path):
    a = tmp_path/"features.npy"
    h = store_array(a,np.zeros((2,3)))
    header = save(tmp_path/"prepared.json",dict(inputs=profile("full"),files={a.name:h}))
    with pytest.raises(ValueError):
        read_features(tmp_path,"reduced",header)
    a.write_bytes(b"truncated")
    with pytest.raises(ValueError):
        read_features(tmp_path,"full",header)
