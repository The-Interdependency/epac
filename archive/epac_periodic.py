"""Element gonols closed as EPAC Public Gonols from nucleon then electron structure.

Precursors: each proton and each neutron is a closed gonol. The nucleus is
their affixiation. Electrons then couple to that closed nucleus. Molecular
construction must not reopen nucleons or electrons. Letters are not axes.

Usage guidance
--------------
Each nucleon, nucleus, electron, shell, and element is an EPAC Public Gonol
on the UCNS carrier. This module does not use ``edcm.gonol``.

    from epac_periodic import construct_element_gonol, construct_periodic_table

    helium = construct_element_gonol("He")
    nucleus = helium.gonol.participants[0]
    assert [p.relation for p in nucleus.participants] == [
        "epac.atomic.proton", "epac.atomic.proton",
        "epac.atomic.neutron", "epac.atomic.neutron",
    ]
"""

from __future__ import annotations

from typing import Iterable

from epac_atomic import AtomicRecord, ElectronState, atomic_number_ordinal_prime, iter_table
from epac_dimensional_arity import (
    geometry_from_declared_couplings,
    oriented_instance_couplings,
    space,
)
from epac_public_gonol import (
    ClosedPublicGonol,
    PublicGonolReceipt,
    construct_public_gonol,
    replay_public_gonol,
)

# Subatomic gonol supplies the carried "harmonic-surviving" for the element symbol.
# We attach the identical value on the periodic (native element) gonol so the
# nuclear harmonic layer is a first-class carried fact on the primary element
# construction path, parallel to subatomic_gonol.
from epac_subatomic import subatomic_gonol as _subatomic_gonol
# Elementary charge in units of e. Nuclear Z is the proton-count sum.
PROTON_CHARGE = 1
NEUTRON_CHARGE = 0
ELECTRON_CHARGE = -1
NUCLEUS_RELATION = "epac.atomic.nucleus"
PROTON_RELATION = "epac.atomic.proton"
NEUTRON_RELATION = "epac.atomic.neutron"


def _carrier_glyph(text: str) -> str | None:
    if len(text) == 1:
        return text
    return None


def _electron_options(electron: ElectronState) -> tuple[tuple[str, str], ...]:
    return (
        ("n", str(electron.n)),
        ("l", str(electron.l)),
        ("m_l", str(electron.m_l)),
        ("m_s", str(electron.m_s)),
        ("shell", electron.shell),
        ("subshell", electron.subshell),
        ("angular-id", electron.angular_id),
        ("radial-nodes", str(electron.radial_nodes)),
        ("z-eff", electron.z_eff),
        ("e-rydberg", electron.e_rydberg),
        ("valence", "true" if electron.valence else "false"),
        ("paired", "true" if electron.paired else "false"),
    )


def _construct_electron(
    electron: ElectronState, *, symbol: str, atom_occurrence: int
) -> ClosedPublicGonol:
    return construct_public_gonol(
        source_id=f"epac.electron:{symbol}#{atom_occurrence}:{electron.index}",
        relation="epac.atomic.electron",
        identity_glyph="e",
        carried_options=_electron_options(electron),
        occurrence=electron.index,
    ).gonol


def _construct_shell(
    n: int,
    electrons: Iterable[ElectronState],
    *,
    symbol: str,
    atom_occurrence: int,
) -> ClosedPublicGonol:
    members = tuple(
        _construct_electron(e, symbol=symbol, atom_occurrence=atom_occurrence) for e in electrons
    )
    return construct_public_gonol(
        source_id=f"epac.shell:{symbol}#{atom_occurrence}:n{n}",
        relation="epac.atomic.shell",
        identity_glyph=_carrier_glyph(str(n)),
        participants=members,
        occurrence=n,
        carried_options=(("n", str(n)),),
    ).gonol


def _proton_dimension_id(symbol: str, atom_occurrence: int, index: int) -> str:
    return f"epac.proton:{symbol}#{atom_occurrence}:{index}"


def _neutron_dimension_id(symbol: str, atom_occurrence: int, index: int) -> str:
    return f"epac.neutron:{symbol}#{atom_occurrence}:{index}"


def _construct_proton(
    *, symbol: str, atom_occurrence: int, index: int
) -> ClosedPublicGonol:
    return construct_public_gonol(
        source_id=_proton_dimension_id(symbol, atom_occurrence, index),
        relation=PROTON_RELATION,
        occurrence=index,
        carried_options=(
            ("charge", str(PROTON_CHARGE)),
            ("symbol", symbol),
            ("kind", "proton"),
        ),
    ).gonol


def _construct_neutron(
    *, symbol: str, atom_occurrence: int, index: int
) -> ClosedPublicGonol:
    return construct_public_gonol(
        source_id=_neutron_dimension_id(symbol, atom_occurrence, index),
        relation=NEUTRON_RELATION,
        occurrence=index,
        carried_options=(
            ("charge", str(NEUTRON_CHARGE)),
            ("symbol", symbol),
            ("kind", "neutron"),
        ),
    ).gonol


def _declared_nuclear_space(record: AtomicRecord, *, atom_occurrence: int):
    """Neutrons couple to protons. Proton-proton and neutron-neutron are not inferred.

    Hydrogen-1 has one proton and no neutrons, so no nuclear 3.
    """

    if record.proton_count != record.Z:
        raise ValueError(f"{record.symbol}: proton count must equal Z")
    if record.neutron_count != record.A - record.Z:
        raise ValueError(f"{record.symbol}: neutron count must equal A-Z")
    proton_ids = [
        _proton_dimension_id(record.symbol, atom_occurrence, index)
        for index in range(record.proton_count)
    ]
    neutron_ids = [
        _neutron_dimension_id(record.symbol, atom_occurrence, index)
        for index in range(record.neutron_count)
    ]
    charges = {
        **{proton_id: PROTON_CHARGE for proton_id in proton_ids},
        **{neutron_id: NEUTRON_CHARGE for neutron_id in neutron_ids},
    }
    declarations = [
        [proton_id, neutron_id] for proton_id in proton_ids for neutron_id in neutron_ids
    ]
    declared = space([*proton_ids, *neutron_ids], declarations, charges=charges)
    for proton_id in proton_ids:
        if neutron_ids:
            oriented_instance_couplings(
                declared, hub_id=proton_id, instance_ids=neutron_ids
            )
    return declared


def _construct_nucleus(record: AtomicRecord, *, atom_occurrence: int) -> ClosedPublicGonol:
    protons = tuple(
        _construct_proton(symbol=record.symbol, atom_occurrence=atom_occurrence, index=index)
        for index in range(record.proton_count)
    )
    neutrons = tuple(
        _construct_neutron(symbol=record.symbol, atom_occurrence=atom_occurrence, index=index)
        for index in range(record.neutron_count)
    )
    if len(protons) != record.Z or len(neutrons) != record.neutron_count:
        raise ValueError(f"{record.symbol}: nucleon gonols must match Z and A-Z")
    geometry = geometry_from_declared_couplings(
        _declared_nuclear_space(record, atom_occurrence=atom_occurrence)
    )
    couplings = geometry["couplings"]
    structure = geometry["structure"] if couplings else None
    return construct_public_gonol(
        source_id=f"epac.nucleus:{record.symbol}#{atom_occurrence}",
        relation=NUCLEUS_RELATION,
        participants=(*protons, *neutrons),
        carried_options=(
            ("Z", str(record.Z)),
            ("A", str(record.A)),
            ("protons", str(record.proton_count)),
            ("neutrons", str(record.neutron_count)),
            ("symbol", record.symbol),
        ),
        occurrence=0,
        couplings=couplings,
        structure=structure,
    ).gonol


def _nucleus_dimension_id(symbol: str, atom_occurrence: int) -> str:
    return f"epac.nucleus:{symbol}#{atom_occurrence}"


def _electron_dimension_id(symbol: str, atom_occurrence: int, index: int) -> str:
    return f"epac.electron:{symbol}#{atom_occurrence}:{index}"


def _declared_atomic_space(record: AtomicRecord, *, atom_occurrence: int):
    """One ``(nucleus, electron_i)`` coupling for every electron instance.

    Closed shells still participate as instances. Letters do not.
    """

    hub = _nucleus_dimension_id(record.symbol, atom_occurrence)
    electron_ids = [
        _electron_dimension_id(record.symbol, atom_occurrence, electron.index)
        for electron in record.electrons
    ]
    charges = {hub: record.Z, **{electron_id: ELECTRON_CHARGE for electron_id in electron_ids}}
    declared = space(
        [hub, *electron_ids],
        [[hub, electron_id] for electron_id in electron_ids],
        charges=charges,
    )
    oriented_instance_couplings(declared, hub_id=hub, instance_ids=electron_ids)
    return declared


def construct_element_gonol(symbol: str, *, occurrence: int = 0) -> PublicGonolReceipt:
    """Close one element Public Gonol whose participants are nucleus + electron shells."""

    record = None
    for item in iter_table():
        if item.symbol == symbol:
            record = item
            break
    if record is None:
        raise ValueError(f"no atomic record for symbol {symbol!r}")
    shells: list[ClosedPublicGonol] = []
    by_n: dict[int, list[ElectronState]] = {}
    for electron in record.electrons:
        by_n.setdefault(electron.n, []).append(electron)
    for n in sorted(by_n):
        shells.append(_construct_shell(n, by_n[n], symbol=symbol, atom_occurrence=occurrence))
    nucleus = _construct_nucleus(record, atom_occurrence=occurrence)
    unpaired = record.unpaired_valence
    promoted = record.promoted_unpaired_valence

    # Nuclear harmonic survival carried from the subatomic layer (first-class
    # fact on the primary periodic element gonol, parallel to subatomic_gonol
    # and to the molecule PublicGonol carry).
    sub_rec = _subatomic_gonol.construct_subatomic_gonol(record.symbol)
    harmonic_survival = dict(sub_rec.gonol.carried_options).get("harmonic-surviving", "none")

    # Lifted spiral (UCNS framed Möbius root-loop) carried as a first-class fact
    # on the native periodic element gonol (parallel to harmonic-surviving).
    # Pure projection of the framed root-loop evidence witnessed by the gonol.
    # For bare elements: standard double-cover frames, axes = element participants,
    # attachment count 0 (attachments are declared at molecule valence sites).
    element_axes = [_nucleus_dimension_id(record.symbol, occurrence)]
    for e in record.electrons:
        element_axes.append(_electron_dimension_id(record.symbol, occurrence, e.index))
    ls_axes = tuple(sorted(element_axes))
    ls_frames = ("positive-local-frame", "reversed-local-frame", "positive-local-frame")
    lifted_spiral_value = "|".join(ls_frames) + ";" + ",".join(ls_axes) + ";0"

    carried = (
        ("symbol", record.symbol),
        ("Z", str(record.Z)),
        ("period", str(record.period)),
        ("group", str(record.group)),
        ("A", str(record.A)),
        ("electron-configuration", record.configuration),
        ("valence-n", str(record.valence_n)),
        ("valence-electrons", str(record.valence_electrons)),
        ("unpaired-valence-count", str(len(unpaired))),
        ("unpaired-valence-lm", ",".join(f"{e.l}:{e.m_l}" for e in unpaired) or "none"),
        ("promoted-unpaired-count", str(len(promoted))),
        ("promoted-unpaired-lm", ",".join(f"{e.l}:{e.m_l}" for e in promoted) or "none"),
        ("valence-angular-ids", ",".join(e.angular_id for e in record.electrons if e.valence)),
        ("harmonic-surviving", harmonic_survival or "none"),
        ("lifted-spiral", lifted_spiral_value),
    )
    geometry = geometry_from_declared_couplings(
        _declared_atomic_space(record, atom_occurrence=occurrence)
    )
    # After minimal-refinement audit showed singleton value, carry one of the
    # distinguishing boundary-structure observables (charged_structure_readout)
    # as a first-class fact on the element gonol (parallel to harmonic/lifted).
    # This is the "maximal" surface: the minimal signal made durable and addressable.
    from epac_dimensional_arity import charged_structure_readout as _csr
    bstruct = _csr(geometry["structure"])
    carried = carried + (("boundary-charged-structure", repr(bstruct)),)
    return construct_public_gonol(
        source_id=f"epac.periodic:{symbol}#{occurrence}",
        relation="epac.atomic.element",
        identity_glyph=_carrier_glyph(symbol),
        participants=(nucleus, *shells),
        carried_options=carried,
        occurrence=occurrence,
        couplings=geometry["couplings"],
        structure=geometry["structure"],
    )


def harmonic_survival_carried_on_element(receipt: PublicGonolReceipt) -> tuple[str, ...]:
    """Return the nuclear harmonic survival carried on a periodic element gonol receipt.

    Sources exclusively from the "harmonic-surviving" carried_option (the
    single source of truth attached at construction from the subatomic layer).
    """
    carried = dict(receipt.gonol.carried_options)
    hs = carried.get("harmonic-surviving", "none")
    if hs and hs != "none":
        return tuple(hs.split(","))
    return ()


def lifted_spiral_carried_on_element(receipt: PublicGonolReceipt) -> tuple:
    """Return the lifted spiral (UCNS framed Möbius) canonical signature carried on an element gonol receipt.

    Sources exclusively from the "lifted-spiral" carried_option (pure projection
    of the framed root-loop evidence witnessed at construction).
    Returns (frames_tuple, sorted_axes_tuple, attachment_count). Missing or malformed evidence raises ValueError.
    Parallel to harmonic_survival_carried_on_element.
    """
    from epac_public_gonol import _lifted_spiral_signature
    return _lifted_spiral_signature(receipt, bare=True)


def boundary_capacity_from_element_receipt(receipt: PublicGonolReceipt) -> tuple:
    """Pure projection of boundary capacity for a bare periodic element gonol.

    Interior modes fixed at 3 (canonical double cover). Boundary dim = len(axes)
    from the carried lifted-spiral. Boundary coupling capacity = 0 (bare element).
    """
    ls = lifted_spiral_carried_on_element(receipt)
    if ls and len(ls) == 3:
        _frames, axes, _ac = ls
        return (3, len(axes) if axes else 0, 0)
    return (3, 0, 0)


def construct_periodic_table() -> dict[str, PublicGonolReceipt]:
    """Construct the frozen public Z=1..18 element-gonol surface.

    ``epac_atomic`` extends through Z=36 for bounded atomic/B research. That
    extension does not silently widen the previously frozen public element
    construction or its molecular comparison population.
    """

    return {
        record.symbol: construct_element_gonol(record.symbol)
        for record in iter_table()
        if record.Z <= 18
    }


def replay_element_gonol(receipt: PublicGonolReceipt) -> PublicGonolReceipt:
    return replay_public_gonol(receipt)


def element_ordinal_prime(gonol: ClosedPublicGonol) -> int:
    """Read the ordinal prime from the Z carried by a closed element occurrence."""
    if gonol.relation not in {"epac.atomic.element", "epac.subatomic.element"}:
        raise ValueError("ordinal prime requires an element gonol")
    values = [value for key, value in gonol.carried_options if key == "Z"]
    if len(values) != 1:
        raise ValueError("element must carry exactly one atomic number Z")
    value = values[0]
    if not value.isascii() or not value.isdecimal() or value.startswith("0"):
        raise ValueError("carried Z must be a canonical positive decimal integer")
    return atomic_number_ordinal_prime(int(value))


def atomic_of(symbol: str) -> AtomicRecord:
    for record in iter_table():
        if record.symbol == symbol:
            return record
    raise ValueError(symbol)


def symbol_of(gonol: ClosedPublicGonol) -> str:
    for key, value in gonol.carried_options:
        if key == "symbol":
            return value
    if gonol.identity_glyph:
        return gonol.identity_glyph
    raise KeyError("symbol")


def carried(gonol: ClosedPublicGonol, key: str) -> str:
    for item_key, value in gonol.carried_options:
        if item_key == key:
            return value
    raise KeyError(key)


__all__ = [
    "construct_element_gonol",
    "construct_periodic_table",
    "replay_element_gonol",
    "element_ordinal_prime",
    "atomic_of",
    "symbol_of",
    "carried",
    "harmonic_survival_carried_on_element",
    "lifted_spiral_carried_on_element",
    "boundary_capacity_from_element_receipt",
]
