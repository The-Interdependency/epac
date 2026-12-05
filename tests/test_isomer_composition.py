"""Run with python -m pytest -q tests/test_isomer_composition.py.

Connectivity and idealized coordinates are independently supplied fixtures.
EPAC supplies the atomic-number ordinal primes used for composition.
"""
from collections import Counter
from math import prod

from epac_atomic import atomic_number_ordinal_prime


def measure(atoms, bonds):
    degrees = Counter(i for pair in bonds for i in pair)
    assert all(degrees[i] == {1: 1, 6: 4, 8: 2}[z] for i, z in enumerate(atoms))
    oxygen = atoms.index(8)
    neighbors = sorted(atoms[b if a == oxygen else a] for a, b in bonds
                       if oxygen in (a, b))
    return prod(atomic_number_ordinal_prime(z) for z in atoms), neighbors


def test_isomers_share_product_and_retain_distinct_oxygen_neighborhoods():
    atoms = [6, 6, 8] + [1] * 6
    ethanol = [(0,1),(1,2),(0,3),(0,4),(0,5),(1,6),(1,7),(2,8)]
    ether = [(0,2),(2,1),(0,3),(0,4),(0,5),(1,6),(1,7),(1,8)]
    assert measure(atoms, ethanol) == (205504, [1, 6])
    assert measure(atoms, ether) == (205504, [6, 6])
    assert measure(atoms[::-1], [(8-a, 8-b) for a,b in ether]) == measure(atoms, ether)
    assert measure([1, 8, 1], [(0, 1), (1, 2)])[0] == 76


def test_geometric_isomers_preserve_composition_and_connectivity():
    # Idealized planar fixtures in arbitrary units. Slots are C,C,Cl,Cl,H,H.
    atoms = (6, 6, 17, 17, 1, 1)
    bonds = ((0, 1, 2), (0, 2, 1), (1, 3, 1), (0, 4, 1), (1, 5, 1))
    cis = ((-1, 0), (1, 0), (-2, 1), (2, 1), (-2, -1), (2, -1))
    trans = (cis[0], cis[1], cis[2], cis[5], cis[4], cis[3])

    def describe(points):
        (x, y), (u, v) = points[2:4]
        return (prod(atomic_number_ordinal_prime(z) for z in atoms),
                bonds, (x - u)**2 + (y - v)**2)

    assert describe(cis)[:2] == describe(trans)[:2]
    assert [describe(p)[2] for p in (cis, trans)] == [16, 20]
    assert describe(tuple((-y + 5, x - 3) for x, y in cis)) == describe(cis)
