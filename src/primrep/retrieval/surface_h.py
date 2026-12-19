"""Unsigned distance to the nearest individual cuboid boundary, Batch H."""
import numpy as np


class Target:
    def __init__(self, boxes):
        self.boxes = sorted(boxes, key=lambda b: tuple(b.features()))
        if not self.boxes:
            raise ValueError("Empty target")
        self.scale = max(1., *(max(abs(b.corners()).max(), b.lengths.max())
                               for b in self.boxes))
        frames = np.stack([b.frame for b in self.boxes])
        centers = np.stack([b.center for b in self.boxes])
        half = np.stack([b.lengths / 2 for b in self.boxes])
        self.axes = []
        for k in range(3):
            axis = frames[:, :, k].copy()
            self.axes.append((axis, (centers * axis).sum(1)[:, None], half[:, k, None]))

    def distances(self, points, block=1024):
        if block < 1 or not len(points):
            raise ValueError("Invalid block or source")
        values = np.empty(len(points))
        for i in range(0, len(points), block):
            p = points[i:i + block].T
            x, y, z = (np.abs(axis @ p - center) - half
                       for axis, center, half in self.axes)
            inside = np.maximum(-np.maximum(np.maximum(x, y), z), 0)
            # Outside, sum squared coordinate excesses. Inside, use nearest face.
            sq = inside * inside
            for delta in (x, y, z):
                np.maximum(delta, 0, out=delta)
                sq += delta * delta
            values[i:i + block] = np.sqrt(sq.min(0))
        if not np.isfinite(values).all():
            raise ValueError("Invalid distance")
        return values

    def rectangles(self, points):
        """Independent oracle: project to each finite rectangle and clamp."""
        best = np.full(len(points), np.inf)
        for box in self.boxes:
            local = (points - box.center) @ box.frame
            h = box.lengths / 2
            nearest = np.clip(local, -h, h)
            for k in range(3):
                for side in (-h[k], h[k]):
                    nearest[:, k] = side
                    delta = local - nearest
                    np.minimum(best, np.einsum("ij,ij->i", delta, delta), out=best)
                nearest[:, k] = np.clip(local[:, k], -h[k], h[k])
        return np.sqrt(best)


def distance(a, b, pa, pb, check=False):
    means = []
    for target, points in ((a, pb), (b, pa)):
        values = target.distances(points)
        if check:
            reference = target.rectangles(points)
            if not np.allclose(values, reference, atol=1e-12 * max(a.scale, b.scale), rtol=0):
                raise ValueError("Six-face disagreement")
        means.append(values.mean())
    return float((means[0] + means[1]) / 2)
