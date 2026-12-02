# Composition model

A composition declares one node, its placement, available function memory and CPU allocation, named resources, exact package versions, function instances and directed port bindings.

Run the structural validator:

```sh
python3 tools/compose.py examples/thermal/composition.json
```

The validator rejects missing package versions, duplicate identities, invalid directions, incompatible contract identifiers or versions, multiple producers for an input, missing required bindings, unowned or multiply owned resources and declared resource overcommit.

Package resource values are estimates supplied by the author. CPU permille is an accounting allocation, not a scheduling model. The node budget excludes whatever capacity the integrator reserves for native services and other work. The sample values are illustrative, not measurements. Contract identity matching does not verify units, semantics, provenance or compatibility beyond the declared identifiers.

The model does not yet resolve dependency graphs beyond exact package references, instantiate code, analyze cycles or scheduling, configure drivers, generate wire bindings, enforce access control or admit a deployment. The example source and observer are logical roles in the host experiment, not separately delivered binaries. Multi-node composition and physical resource enforcement require additional design and evidence.
