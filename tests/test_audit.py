"""Independent tiny W15 examples. No released programs needed."""

from copy import deepcopy

import pytest

from primrep.audit import summarize
from primrep.blind import sample, targets


def test_sampler_filters_groups_and_duplicates():
    rows = {str(i): dict(category="chair", partition="training", upstream="train", group=str(i))
            for i in range(51)}
    rows["same"] = rows["0"].copy()
    rows["v"] = dict(rows["1"], partition="validation", group="v")
    rows["t"] = dict(rows["1"], category="table", group="t")
    chosen = sample(rows, ["50"])
    assert chosen == sample(dict(reversed(list(rows.items()))), ["50"])
    assert {rows[k]["group"] for k in chosen} == {str(i) for i in range(50)}
    with pytest.raises(ValueError):
        sample(rows, ["50", "49"])
    rows["1"]["upstream"] = "held"
    with pytest.raises(ValueError):
        sample(rows, [])


def test_copied_subtree_excluded():
    head = dict(instance="a", operations=[], parent=None, local_index=1)
    child = dict(instance="b", operations=[], parent="a", local_index=0)
    copy = dict(head, instance="c", operations=["reflect"])
    repeat = dict(child, instance="d", operations=["translate"])
    tree = dict(leaves=[dict(path=path, declaration_index=i)
                        for i,path in enumerate([[head,child], [head,repeat], [copy,child]])])
    found = sorted(targets(tree), key=lambda v:v["depth"])
    assert len(found) == 2
    assert found[0]["members"] == [0,1] and found[1]["members"] == [0]


def test_gate_uses_macro_average_and_exact_boundary():
    nodes = [dict(leaf=True, parent=None, local=i, flat=i) for i in range(3)]
    cases = {i:dict(nodes=deepcopy(nodes)) for i in range(40)}
    labels = {i: (["b","a","ambiguous"] if i < 4 else ["a","b","c"]) for i in cases}
    ranks = dict(a=1, b=2, c=2)
    summary, _ = summarize(cases, labels, ranks)
    assert summary["correct"] == 72 and summary["violations"] == 4
    assert summary["ambiguous"] == 8 and summary["equal"] == 36
    assert summary["mean"] == .9 and summary["eligible"]
    labels[4] = ["c","a","ambiguous"]
    assert not summarize(cases, labels, ranks)[0]["eligible"]
    labels[4] = ["ambiguous"]*3
    assert summarize(cases, labels, ranks)[0]["evaluable"] == 39
    assert not summarize(cases, labels, ranks)[0]["eligible"]


def test_flat_is_separate():
    case = dict(nodes=[dict(leaf=True, parent=i, local=0, flat=i) for i in range(2)])
    args = ({"a":case}, {"a":["x","y"]}, dict(x=2,y=1))
    assert summarize(*args)[0]["mean"] is None
    proxy = summarize(*args, flat=True)[0]
    assert proxy["violations"] == 1 and "eligible" not in proxy
