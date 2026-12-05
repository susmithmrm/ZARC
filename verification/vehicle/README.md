# Integrated virtual vehicle development fixture

Status: candidate C0 development experiment, acceptance NOT RUN. The frozen 5.0.0 SRS and H0 acceptance rules are unchanged. The logical fixture is intentionally separate from production requirements.

Four native H743ZI Zephyr nodes share an isolated virtual CAN FD hub. Sensor reads the board button; gateway rejects one explicitly malformed test frame and forwards valid frames; body drives its bench LED/PWM command; observer checks the routed frames. The observer is not a powertrain model. Two runs of each variant capture raw UART from all nodes and independently assert the body's LED state. The local demonstration requirement changes duty from 50% to 25%; only body firmware configuration changes. The model's physical fidelity, exact timing determinism, PWM electrical accuracy and safety qualification are not claimed.

The evidence contract and host verifier will bind raw captures, provenance and an unchanged H0 synthetic exchange package; neither H0 nor SIL evidence is reclassified as physical or independently accepted. A separate local, read-only telemetry view may display bench values, never issue ECU commands. Standard vehicle-catalog semantics, synchronization across providers, physical correlation, full product runtime and independent review remain separate work.
