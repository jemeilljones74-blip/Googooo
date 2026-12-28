# LUMEN DNA Sentinel — Read-only transaction monitor

## Implemented in this increment
- Accepts normalized transaction metadata exported by a user or a separate provider adapter.
- Flags duplicate event identifiers, unsupported chain labels, configured outgoing-amount thresholds, and outgoing destinations absent from a configured SHA-256 fingerprint allowlist.
- Uses deterministic rules and hashed event identifiers in findings.
- Enforces input validation and a 10,000-record cap.
- Produces a report with explicit read-only / no-enforcement metadata.

## Safety and scope
- No RPC calls, wallet connection, exchange connection, signing, key import, seed phrase access, transaction submission, cancellation, or fund movement.
- The monitor does not prove that a transaction is fraudulent. Findings are review signals, not accusations.
- Destination fingerprints are only useful if the approved list is maintained securely and independently.
- Amount thresholds are user-configured review thresholds, not universal fraud rules.
- This is a prototype analyzer, not a production custody or fraud-prevention control.

## Run
`python -m unittest discover -s tests -p "test_*sentinel*.py" -v`
