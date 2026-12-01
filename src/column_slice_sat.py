"""Complete SAT model for an 18-by-21 binary 3-cover whose anchor cells have
sizes (2,6,b,10-b), with b=6,7,8. An interrupted search proves nothing.
Requires python-sat. See research/column-structure.md for the normalization.
"""
from argparse import ArgumentParser
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
import json

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Solver


def problem(b):
    pool, cnf = IDPool(), CNF()
    triples = list(combinations(range(6), 3))[1:]
    row_groups = [0] * 2 + [1] * 6 + [2] * b + [3] * (10 - b)
    rows = []
    for i, group in enumerate(row_groups):
        row = [bool(group & 2), bool(group & 1)]
        for j, triple in enumerate(triples):
            if group == 0:
                row.append(i == 0)
            elif group == 1:
                row.append(i - 2 in triple)
            else:
                row.append(pool.id(('bit', i, j)))
        rows.append(row)

    for j in range(2, 21):
        last = [row[j] for row in rows[8:]]
        # Four ones among the fixed eight rows; all columns have total 8..10.
        for tail in combinations(last, 7):
            cnf.append([-v for v in tail])
            cnf.append(list(tail))
        if b == 6:
            cnf.extend(CardEnc.equals(last[:b], bound=3, vpool=pool,
                                      encoding=EncType.seqcounter).clauses)

    # Sort the rows independently within each free anchor cell.
    for i in range(8, 17):
        if row_groups[i] != row_groups[i+1]:
            continue
        eq = pool.id(('prefix', i, 0))
        cnf.append([eq])
        for j in range(2, 21):
            left, right = rows[i][j], rows[i+1][j]
            cnf.append([-eq, -left, right])
            if j == 20:
                break
            next_eq = pool.id(('prefix', i, j))
            cnf.append([-eq, left, right, next_eq])
            cnf.append([-eq, -left, -right, next_eq])
            eq = next_eq

    witness = {}
    for cols in combinations(range(21), 3):
        for pat in product((False, True), repeat=3):
            alternatives = []
            for row in rows:
                conjunct = []
                for j, value in zip(cols, pat):
                    cell = row[j]
                    if type(cell) is bool:
                        if cell != value:
                            break
                    else:
                        conjunct.append(cell if value else -cell)
                else:
                    if not conjunct:  # A fixed row covers this pattern.
                        break
                    if len(conjunct) == 1:
                        alternatives.append(conjunct[0])
                    else:
                        key = tuple(conjunct)
                        if key not in witness:
                            var = pool.id(('witness', key))
                            for lit in key:
                                cnf.append([-var, lit])
                            witness[key] = var
                        alternatives.append(witness[key])
            else:
                cnf.append(alternatives)
    return cnf, rows


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('b', type=int, choices=(6, 7, 8))
    parser.add_argument('--conflicts', type=int, default=50000)
    parser.add_argument('--dimacs', type=Path)
    parser.add_argument('--solver', default='cadical195')
    parser.add_argument('--candidate', type=Path)
    args = parser.parse_args()
    if args.conflicts <= 0:
        parser.error('use a positive conflict budget')
    cnf, rows = problem(args.b)
    if args.dimacs:
        cnf.to_file(str(args.dimacs))
    with Solver(name=args.solver, bootstrap_with=cnf) as solver:
        solver.conf_budget(args.conflicts)
        start = perf_counter()
        result = solver.solve_limited()
        stats = solver.accum_stats()
        print(json.dumps(dict(b=args.b, result=result, vars=cnf.nv,
            clauses=len(cnf.clauses), seconds=round(perf_counter()-start, 2),
            stats=stats)), flush=True)
        if result:
            true_vars = {x for x in solver.get_model() if x > 0}
            array = [[int(c if type(c) is bool else c in true_vars)
                      for c in row] for row in rows]
            assert all(len({(r[i], r[j], r[k]) for r in array}) == 8
                       for i,j,k in combinations(range(21), 3))
            if args.candidate:
                args.candidate.write_text(
                    '\n'.join(' '.join(map(str,row)) for row in array)+'\n',
                    encoding='ascii')
            else:
                print(json.dumps(array))


if __name__ == '__main__':
    main()
