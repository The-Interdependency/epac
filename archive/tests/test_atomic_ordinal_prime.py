"""Run with python -m pytest -q tests/test_atomic_ordinal_prime.py."""

import pytest

from epac_atomic import atomic_number_ordinal_prime, iter_table
from epac_molecular import construct_molecule
from epac_periodic import construct_element_gonol, element_ordinal_prime
from epac_public_gonol import construct_public_gonol, replay_public_gonol
from epac_subatomic.subatomic_gonol import construct_subatomic_gonol


def test_every_element_has_the_prime_at_its_one_based_rank():
    expected = [
        n for n in range(2, 648)
        if all(n % divisor for divisor in range(2, n))
    ]
    assert [atomic_number_ordinal_prime(z) for z in range(1, 119)] == expected
    assert [record.ordinal_prime for record in iter_table()] == expected[:36]


@pytest.mark.parametrize("z", [0, -1, 119])
def test_ordinal_prime_rejects_out_of_range_atomic_numbers(z):
    with pytest.raises(ValueError):
        atomic_number_ordinal_prime(z)


@pytest.mark.parametrize("z", [True, False, 8.0, "8"])
def test_ordinal_prime_rejects_noninteger_atomic_numbers(z):
    with pytest.raises(TypeError):
        atomic_number_ordinal_prime(z)


def test_shared_element_readout_on_replay_and_molecular_occurrences():
    for construct in (construct_element_gonol, construct_subatomic_gonol):
        receipt = replay_public_gonol(construct("C"))
        assert element_ordinal_prime(receipt.gonol) == 13
    water = replay_public_gonol(construct_molecule("H2O").receipt)
    assert [(atom.occurrence, element_ordinal_prime(atom)) for atom in water.gonol.participants] == [
        (0, 2), (1, 2), (2, 19),
    ]
    with pytest.raises(ValueError, match="element gonol"):
        element_ordinal_prime(water.gonol)


@pytest.mark.parametrize("values", [(), ("8", "6"), ("08",), ("+8",), ("８",), ("119",)])
def test_element_readout_rejects_missing_ambiguous_or_invalid_z(values):
    receipt = construct_public_gonol(
        source_id="test:ordinal-prime",
        relation="epac.atomic.element",
        carried_options=[("Z", value) for value in values],
    )
    with pytest.raises(ValueError):
        element_ordinal_prime(receipt.gonol)
