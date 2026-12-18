"""Observation-only adapter for the pinned ShapeAssembly executor."""

from collections import deque
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from types import FunctionType, SimpleNamespace

import numpy as np


REVISION = "cc22bd84afb65e8e37c7d14bebd9a4a629b5d943"
EXECUTOR_SHA = "fe381b8e7a73ae64e006b2f69f894be611dbd583169f9e1939cc5971f2835165"


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def load_executor(root: Path):
    file = root / "code/ShapeAssembly.py"
    if sha256(file.read_bytes()).hexdigest() != EXECUTOR_SHA:
        raise ValueError("Unexpected executor source")
    spec = spec_from_file_location("shapeassembly_pinned", file)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    # Restore NumPy's former np.float alias only in this pinned module (line 755).
    # The native control and the observer share the same environment.
    module.np = SimpleNamespace(**{**vars(np), "float": float})
    module.torch.set_num_threads(1)
    module.faiss.omp_set_num_threads(1)
    return module


def geometry(cube):
    columns = [v.detach().cpu().numpy() for v in (cube.rfnorm, cube.tfnorm, cube.ffnorm)]
    return dict(center=cube.pos.tolist(), lengths=cube.dims.tolist(),
                frame=np.column_stack(columns).tolist(), dtype=str(cube.pos.dtype))


def observe(sa, hierarchy, category, shape):
    """Trace creation events without changing upstream code, queue or tensor math."""
    visits = []

    class Observer(sa.Program):
        def __init__(self):
            super().__init__()
            self.events = {}
            self.lines = []
            self.declarations = 0
            visits.append(self)

        def execute(self, line):
            index = len(self.lines)
            self.lines.append(line)
            before = len(self.cuboids)
            result = super().execute(line)
            new = list(self.cuboids)[before:]
            if "Cuboid(" in line:
                name = line.split("=")[0].strip()
                if name != "bbox":
                    if new != [name]:
                        raise ValueError("Reused cuboid name")
                    self.events[name] = (self.declarations, name, ())
                    self.declarations += 1
            elif "reflect(" in line or "translate(" in line:
                reflected = "reflect(" in line
                args = self.parseReflect(line) if reflected else self.parseTranslate(line)
                source, axis, *parameters = args
                local, original, previous = self.events[source]
                if len(new) != (1 if reflected else parameters[0]):
                    raise ValueError("Unexpected symmetry multiplicity")
                for copy, name in enumerate(new, 1):
                    if self.cuboids[name].parent != source:
                        raise ValueError("Executor and trace disagree on symmetry parent")
                    op = dict(operation="reflect" if reflected else "translate",
                              source=source, axis=axis, parameters=parameters,
                              statement=index, copy=copy)
                    self.events[name] = (local, original, previous + (op,))
            elif new:
                raise ValueError("Unrecognised cuboid creation")
            return result

    native = sa.hier_execute
    traced = FunctionType(native.__code__, {**native.__globals__, "Program": Observer},
                          native.__name__, native.__defaults__)
    cubes = traced(hierarchy, return_cubes=True)
    queue = deque([(hierarchy, [], (), None)])
    rows, seen = [], set()
    for program in visits:
        node, path, prefix, parent = queue.popleft()
        if node["prog"] != program.lines or set(program.cuboids) != set(program.events):
            raise ValueError("Cannot reconcile executed node")
        local_ids = {}
        for name, cube in program.cuboids.items():
            index, original, events = program.events[name]
            sequence = tuple((e["statement"], e["copy"]) for e in events)
            key = prefix + ((index, sequence),)
            uid = digest([category, shape, key])
            if uid in seen:
                raise ValueError("Instance identity collision")
            seen.add(uid)
            local_ids[name] = uid
            chain = path + [dict(program=node["name"], local_index=index,
                                 declaration=original, runtime_name=name, instance=uid,
                                 parent=parent, source=local_ids[original], operations=events)]
            child = node["children"][index + 1]  # exclude bbox
            if child:
                queue.append((child, chain, key, uid))
                continue
            if cubes[len(rows)] is not cube:
                raise ValueError("Executor leaf identity mismatch")
            rows.append((key, dict(instance=uid, path=chain, executor_index=len(rows),
                                   raw=geometry(cube))))
    if queue or not rows or len(rows) != len(cubes):
        raise ValueError("Incomplete hierarchy trace")
    for rank, (_, row) in enumerate(sorted(rows, key=lambda item: item[0])):
        row["declaration_index"] = rank
    return [row for _, row in rows]
