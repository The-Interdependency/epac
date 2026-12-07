# Current EPAC skill snapshot

The established 42-skill subset and its referenced doctrine were refreshed from
`The-Interdependency/skill-lib@b3bcb5f51c19dd9f5e61a38a4d7cb72af178c9cc`
against EPAC baseline `fbe6d4c791787b796e46f0ff5f404e87e43ad520`.
The canonical propagator generated `.agents/skills/README.md`; strict drift
verification independently matched all 42 skills and referenced doctrine.
No skill was added, no installation dependency artifacts were tracked, and no
EPAC domain implementation, historical evidence, release or authority changed.

The earlier operational-snapshot statement in `PROVENANCE.md` and its corresponding
row in `work-graph.json` are frozen inputs to the join-term-v0 evidence replay;
those exact bytes are preserved. This current snapshot record supersedes only
their operational skill-source reference, not the research relation, verification
status, or historical artifact identity. For current agent work, read the pinned
source in `.agents/skills/README.md` and this record; for historical replay, read
the evidence-bound source files and receipts at their exact original identities.

## Usage guidance

From the immutable skill-lib checkout at the SHA above, run:

```bash
python tools/check_consumer_drift.py ../epac --require-vendored --strict-sha \
  --sha b3bcb5f51c19dd9f5e61a38a4d7cb72af178c9cc
```

`hmmm`: This propagation does not confer deployment or scientific standing.
