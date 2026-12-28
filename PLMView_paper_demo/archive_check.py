"""Recompute split scores from the released VPOD archive using only Python's standard library.

Run python3 -B archive_check.py. Only reads named text and numeric arrays in the zip.
Newick parsing is deliberately limited to the tree dialects in this archive.
"""
import ast
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import struct
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
ARCHIVE = BASE / 'data' / 'VPOD_wt.zip'
TOP = 'VPOD_wt/'
TREES = TOP + 'output_trees/'
PLM = 'PLMView/vpod.nhx'
NBS = 'SSN/vpod_SSN_average_nbs.nhx'
DET = TOP + 'Functional_Determinants/raw_output/'
SIDES = ('left', 'right')


@dataclass
class Node:
    name: str
    leaves: frozenset
    children: tuple


def parse_tree(text):
    text = re.sub(r'\[[^\]]*\]', '', text).strip()
    text = re.sub(r':[^,();]+', '', text)
    tokens = re.findall(r'[(),;]|[^(),;\s]+', text)
    nodes = []
    i = 0

    def visit():
        nonlocal i
        kids = []
        if tokens[i] == '(':
            i += 1
            kids.append(visit())
            while tokens[i] == ',':
                i += 1
                kids.append(visit())
            assert tokens[i] == ')'
            i += 1
        label = ''
        if tokens[i] not in (',', ')', ';'):
            label = tokens[i]
            i += 1
        if kids:
            leaves = frozenset().union(*(k.leaves for k in kids))
            assert len(leaves) == sum(len(k.leaves) for k in kids)
        else:
            assert re.fullmatch('VPOD_[0-9]+', label), label
            leaves = frozenset([label])
        node = Node(label, leaves, tuple(kids))
        nodes.append(node)
        return node

    root = visit()
    assert tokens[i:] == [';']
    wrappers = 0
    while len(root.children) == 1:
        wrappers += 1
        root = root.children[0]
    clades = {n.leaves for n in nodes if 1 < len(n.leaves) < len(root.leaves)}
    return root, nodes, wrappers, clades


def fasta(archive, member):
    records = {}
    for line in archive.read(member).decode().splitlines():
        if line.startswith('>'):
            name = line[1:].split()[0]
            assert name not in records
            records[name] = ''
        elif line.strip():
            records[name] += line.strip()
    return records


def matrix(data, rows, width):
    assert data[:8] == b'\x93NUMPY\x01\x00'
    start = 10 + struct.unpack_from('<H', data, 8)[0]
    header = ast.literal_eval(data[10:start].decode('ascii').strip())
    assert header == {'descr': '<f8', 'fortran_order': False, 'shape': (rows, width)}
    assert len(data) == start + rows * width * 8
    return list(struct.iter_unpack('<' + str(width) + 'd', data[start:]))


def site_stats(archive, node, msa):
    width = len(next(iter(msa.values())))
    ids = list(msa)
    name = node.name
    member = DET + 'out_score_vpod/vpod_' + name + '.npy'
    scores = dict(zip(ids, matrix(archive.read(member), len(msa), width)))
    assert len(node.children) == 2
    indices, means = {}, {}
    for side, child in zip(SIDES, node.children):
        group = fasta(archive, DET + 'out_logo_vpod/' + name + '_' + side + '.fasta')
        assert group == {key: msa[key] for key in ids if key in child.leaves}
        indices[side] = list(group)
        means[side] = [math.fsum(scores[k][j] for k in group) / len(group) for j in range(width)]
    for k, seq in msa.items():
        assert all(math.isfinite(s) and (aa not in '-.' or s == 0)
                   for aa, s in zip(seq, scores[k]))
    delta = [a - b for a, b in zip(means['left'], means['right'])]
    scale = max(map(abs, delta))
    assert scale > 0
    # In this archive all descendants are sampled. Summing a sequence's MSA row
    # reconstructs its node coordinate before subtracting the decision threshold.
    coords = {s: {key: math.fsum(scores[key]) for key in indices[s]} for s in SIDES}
    ranges = {s: [min(vals.values()), max(vals.values())] for s, vals in coords.items()}
    norm2 = math.fsum(y*y for side in coords.values() for y in side.values())
    assert ranges['left'][1] < ranges['right'][0]
    if len(node.leaves) == sum(map(len, coords.values())):
        assert math.isclose(norm2, 1., abs_tol=1e-4)
    order = sorted(range(width), key=lambda j: -abs(delta[j]))
    gaps = [sum(msa[k][j] in '-.' for group in indices.values() for k in group)
            for j in range(width)]

    def column(j):
        summary = {'msa_column_1based': j + 1, 'left_mean': means['left'][j],
                   'right_mean': means['right'][j], 'raw_left_minus_right': delta[j],
                   'paper_fc': delta[j] / scale, 'plot_code_fc': -delta[j] / scale}
        for side, group in indices.items():
            hist = Counter(msa[k][j] for k in group)
            summary[side + '_counts'] = dict(hist)
            summary[side + '_sum'] = math.fsum(scores[k][j] for k in group)
        return summary

    def example(j):
        summary = column(j)
        summary['rows'] = []
        for side, group in indices.items():
            for key in group:
                letter = msa[key][j]
                pos = sum(aa not in '-.' for aa in msa[key][:j+1]) if letter not in '-.' else None
                summary['rows'].append({'side': side, 'id': key, 'aa': letter,
                                        'position_1based': pos, 'h': scores[key][j]})
        return summary

    result = {
        'score_file': member, 'score_shape': [len(ids), width],
        'actual_left_right': [len(c.leaves) for c in node.children],
        'sample_left_right': [len(indices[k]) for k in SIDES],
        'child_nodes': [c.name for c in node.children],
        'recovered_coordinates': coords, 'coordinate_ranges': ranges,
        'squared_coordinate_norm': norm2,
        'sample_ids': indices, 'sample_cells_with_gaps': sum(gaps),
        'max_abs_raw_difference': scale,
        'top_five_by_abs_fc': [column(j) for j in order[:5]],
        'top_example': example(order[0]),
        'paper_fc': [x / scale for x in delta],
        'plot_code_fc': [-x / scale for x in delta],
        'means': means, 'gap_counts': gaps,
    }
    gapped = next((j for j in order if gaps[j] and gaps[j] < sum(map(len, indices.values()))), None)
    result['strongest_gapped_example'] = example(gapped) if gapped is not None else None
    gapless = next((j for j in order if not gaps[j]), None)
    mixed = next((j for j in order if gaps[j] and
                  all(any(msa[k][j] not in '-.' for k in group) for group in indices.values())), None)
    result['strongest_gapless_example'] = example(gapless) if gapless is not None else None
    result['strongest_partial_gap_example'] = example(mixed) if mixed is not None else None
    return result


def run():
    with ZipFile(ARCHIVE) as f:
        seq = fasta(f, TOP + 'input/vpod.fasta')
        anchors = fasta(f, TOP + 'input/vpod_anchors.fasta')
        for source, names in [('anchors_used.txt', anchors), ('sequences_used.txt', seq)]:
            listed = f.read(TOP + 'PLMV_comparison/' + source).decode().splitlines()
            assert len(listed) == len(names) and set(listed) == {k + '.pt' for k in names}
        sample = fasta(f, DET + 'out_sample_vpod/vpod.fasta')
        msa = fasta(f, DET + 'out_sample_vpod/vpod_ali.fasta')
        assert len(set(map(len, msa.values()))) == 1
        assert {k: v.replace('-', '').replace('.', '') for k, v in msa.items()} == sample
        assert all(seq[k] == v for k, v in sample.items())
        trees = {key[len(TREES):]: parse_tree(f.read(key).decode())
                 for key in f.namelist() if key.startswith(TREES) and key.endswith(('.nhx', '.treefile'))}
        root, nodes, _, reference = trees[PLM]
        table = {}
        for key, (top, _, wrappers, clades) in trees.items():
            assert top.leaves == seq.keys(), key
            table[key] = {
                'root_name': top.name, 'unary_root_wrappers_removed': wrappers,
                'root_child_names': [k.name for k in top.children],
                'root_child_sizes': [len(k.leaves) for k in top.children],
                'nontrivial_clades': len(clades), 'shared_with_plmview': len(clades & reference),
                'shared_with_nbs': len(clades & trees[NBS][3]),
                'root_intersection_with_plmview': [[len(a.leaves & b.leaves) for b in top.children]
                                                   for a in root.children],
            }
        by_name = {n.name: n for n in nodes if n.name}
        targets = f.read(DET + 'out_sample_vpod/vpod_nodes.txt').decode().strip().split(',')
        sites = {key: site_stats(f, by_name[key], msa) for key in targets}
        return {
            'archive': ARCHIVE.name, 'sha256': sha256(ARCHIVE.read_bytes()).hexdigest(),
            'n_sequences': len(seq), 'n_anchors': len(anchors),
            'anchor_ids_in_sequences': len(seq.keys() & anchors.keys()),
            'expected_two_view_shape': [len(seq), 2 * len(anchors)],
            'msa_shape': [len(msa), len(next(iter(msa.values())))], 'msa_order_ids': list(msa),
            'tree_comparison': table,
            'comparison_method': 'Distinct descendant leaf sets of size 2..N-1, rooted as stored. '
                                 'No rerooting or support weighting. Intersection matrix rows = PLMView children, '
                                 'columns = compared tree children. Branch order follows the files.',
            'root_groups': {key: [sorted(c.leaves) for c in trees[key][0].children] for key in [PLM, NBS]},
            'scoring_method': 'NPY rows in common MSA order. Gaps count as zero, denominator includes all '
                              'sampled rows of the corresponding child. Paper FC is left minus right over '
                              'the maximum absolute difference. Plot code uses reversed sign. All positions one-based.',
            'splits': sites,
        }


if __name__ == '__main__':
    result = run()
    out = BASE / 'archive_summary.json'
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')
    print('MSA', result['msa_shape'])
    for key in [PLM, NBS]:
        print(key, result['tree_comparison'][key])
    for k, part in result['splits'].items():
        print(k, part['actual_left_right'], part['sample_left_right'], part['top_five_by_abs_fc'][0])
    gapped = result['splits']['I277']['strongest_gapped_example']
    if gapped:
        print('Gap example', {k:v for k,v in gapped.items() if k != 'rows'},
              next(row for row in gapped['rows'] if row['aa'] in '-.'))
