# LUMEN BTC-M1 + DNA Security Engine

## Purpose
An offline, defensive software reference implementation that maps the user's
five-stage DNA Walker Reaction Model to a fail-closed trusted-configuration
replacement workflow for a mining-platform supervisory system.

## Preserved DNA Walker concepts
1. Initial attachment
2. Next-foothold recognition
3. Strand displacement
4. Release / forward movement
5. Reattachment

The separate DL1.37 branching concept is represented here as competing candidate
recovery routes. Only candidates passing all verification gates are eligible.
The uniquely lowest-risk eligible route is selected; ties and empty candidate
sets quarantine the controller.

## Safety and correctness properties
- The active configuration remains unchanged while a candidate is staged.
- Signature, provenance, policy, compatibility, and health gates are required.
- Re-verification occurs before release.
- Failed post-switch health verification rolls back to the previous version.
- No candidate code is downloaded, interpreted, or executed.
- Reaction probabilities are analytic research outputs only; they never
  authorize security decisions.
- No miner, wallet, pool, host operating system, or network is contacted.

## Run tests
From the repository root:

`python -m unittest tests.test_btc_m1_dna_security -v`

## Important limitations
This is a testable in-memory reference model, not a production security product.
The evidence booleans are fixtures. A production system would need independently
reviewed cryptographic signature verification, trusted key management, secure
boot / measured boot integration, rollback protection, access control, and
qualified security testing. It has not been biologically validated and does not
change Bitcoin's SHA-256 proof-of-work algorithm.
