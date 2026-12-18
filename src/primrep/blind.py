"""W15. Prepare anonymous projections without loading semantic ranks."""

import argparse
from collections import defaultdict
from pathlib import Path
import struct
import zlib

import numpy as np
from scipy.spatial import ConvexHull

from primrep.batch_d import load_dataset, read_checked, read_shape, save, sha
from primrep.data.assembly import digest
from primrep.geometry.boxes import Box
from primrep.wp02 import atomic_write


SEED = "3dprimrep-sprint0-audit-v1"


def sample(rows, excluded):
    groups = defaultdict(list)
    for key, row in rows.items():
        group = row["group"]
        if row["category"] == "chair" and row["partition"] == "training" and group not in excluded:
            if row["upstream"] != "train":
                raise ValueError("Held-out chair in audit pool")
            groups[group].append(key)
    chosen = sorted(groups, key=lambda g: digest([SEED, g]))[:50]
    if len(chosen) != 50:
        raise ValueError("Insufficient eligible groups")
    return [min(groups[g], key=lambda k: digest([SEED, g, k])) for g in chosen]


def targets(record):
    nodes = {}
    for i, leaf in enumerate(record["leaves"]):
        for depth, step in enumerate(leaf["path"], 1):
            if step["operations"]:
                break
            item = nodes.setdefault(step["instance"], dict(
                depth=depth, parent=step["parent"], local=step["local_index"],
                leaf=depth == len(leaf["path"]), flat=leaf["declaration_index"], members=[]))
            item["members"].append(i)
    return [nodes[k] for k in sorted(nodes, key=lambda k: digest([SEED, "blind", k]))]


def png(image):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))
    h, w = image.shape[:2]
    pixels = b"".join(b"\0"+row.tobytes() for row in image)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w,h,8,2,0,0,0))
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def views(record, nodes):
    # Two orthographic views. Draw context first so occlusion cannot hide a target.
    coords = []
    for r in record["leaves"]:
        b = r["canonical"]
        coords.append(Box(b["features"][:3], b["features"][3:6], b["rotation"]).corners())
    n = 84
    image = np.full(((len(nodes)+7)//8*98, min(8, len(nodes))*172, 3), 255, dtype=np.uint8)
    for view, theta in enumerate((.60, -1.05)):
        s, c = np.sin(theta), np.cos(theta)
        p = np.array(coords) @ np.array([[c, .32*s], [0, -.95], [-s, .32*c]])
        p -= (p.max((0,1)) + p.min((0,1))) / 2
        p = p * ((n-6)/(2*np.abs(p).max())) + n/2
        fills = []
        for box in p:
            hull = ConvexHull(box)
            y, x = np.mgrid[:n,:n]
            d = np.maximum.reduce([a*x+b*y+c0 for a,b,c0 in hull.equations])
            fills.append((d <= 0, (d >= -.9) & (d <= .4)))
        for j, item in enumerate(nodes):
            top, left = j//8*98, j%8*172
            block = image[top:top+98, left:left+172]
            tile = block[:n, view*n:(view+1)*n]
            for i in sorted(range(len(fills)), key=lambda i: i in item["members"]):
                fill, edge = fills[i]
                active = i in item["members"]
                tile[fill] = [255,142,57] if active else [222,230,238]
                tile[edge] = [164,48,10] if active else [129,146,161]
            block[86:90,3:165] = [53,98,145] if item["leaf"] else [161,65,160]
            for level in range(item["depth"]):
                block[91:96,3+level*9:9+level*9] = 40
    return image


def prepare(root, checksum, out):
    info, rows = load_dataset(root, checksum)
    excluded = read_checked(root/"development.json", info["development"])
    keys = sample(rows, excluded)
    private, sizes, hashes = {}, {}, {}
    sheets = out / "blind"
    sheets.mkdir(parents=True, exist_ok=True)
    for start in range(0, 50, 5):
        pictures = []
        for index in range(start, start+5):
            key = keys[index]
            case = f"{index+1:02}"
            record = read_shape(root, rows[key])
            nodes = targets(record)
            private[case] = dict(key=key, nodes=nodes, leaves=len(record["leaves"]))
            sizes[case] = len(nodes)
            pictures.append(views(record, nodes))
        width = max(im.shape[1] for im in pictures)
        rows_image = []
        for picture in pictures:
            rows_image.append(np.pad(picture, ((0,0),(0,width-picture.shape[1]),(0,0)),
                                     constant_values=255))
            rows_image.append(np.full((5,width,3), 50, dtype=np.uint8))
        path = sheets / f"{start+1:02}.png"
        data = png(np.concatenate(rows_image))
        if path.exists() and path.read_bytes() != data:
            raise ValueError("Blind sheet changed")
        if not path.exists():
            atomic_write(path, data)
        hashes[path.name] = sha(path)
    hidden = save(out / "private.json", private)
    packet = dict(sizes=sizes, dataset=checksum, sheets=hashes, private=hidden, seed=SEED)
    print(save(out/"packet.json", packet), sum(sizes.values()), sizes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("checksum")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.dataset, args.checksum, args.output)
