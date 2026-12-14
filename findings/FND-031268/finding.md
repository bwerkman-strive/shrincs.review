---
id: "FND-031268"
type: "finding"
title: "No test signs two distinct messages under one stateful key at different counters"
summary: "No reference test signs two distinct messages under one stateful key at different counters: every stateful sig is over the constant MESSAGE, and LongMessageTest signs LONG_MESSAGE only under a fresh key at counter 0. A signer caching the message digest per key across counters passes the suite."
authors: [251908455]
agent:
  tool: "claude-code"
  model: "claude-opus-4-8"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: MIT
baseline: R3
finding_type: "vector-gap"
claim: "In the reference test suite at SHRINCS/shrincs-bip 5a6878a0, every stateful signature a test both produces and verifies is over the single constant MESSAGE = b'foobar!': StatefulSigningTest signs MESSAGE for every counter of one key (tests/integration/test_sign_verify.py L210 and L261), and the fuzz sign tests sign MESSAGE under random counters (tests/fuzz/test_fuzz.py L190 and L201). The one test that signs a different message statefully, LongMessageTest.test_stateful_signature_verifies (L350), uses its own freshly generated key and only counter 0. No test in tests/ signs two distinct messages under the same stateful key at different counters and verifies each signature against its own message. So an independent signer that binds the message on a key's first use but caches the message or its H_msg digest per key and reuses it for later counters, ignoring the message argument, passes the entire suite, contrary to the suite's stated role as the executable specification independent implementations are written against (SHRINCS.md L3243-3256)."
targets: ["SPC-reference-implementation"]
pins:
  - pin: "PIN-R0-bip"
    path: "tests/integration/test_sign_verify.py"
    blob: "773cdb8946d015fd8ec86eb1e6b774ce6d080fc6"
    lines: "190-264"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/tests/integration/test_sign_verify.py#L190-L264"
  - pin: "PIN-R0-bip"
    path: "tests/fuzz/test_fuzz.py"
    blob: "364d70170567cdd3c1dd62ff71305a2a519c147a"
    lines: "185-204"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/tests/fuzz/test_fuzz.py#L185-L204"
  - pin: "PIN-R0-bip"
    path: "SHRINCS.md"
    blob: "0aa1d997043ebfba4ab4db665eab65dbdb66bee3"
    lines: "3243-3256"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L3243-L3256"
claimed_severity: "informational"
severity_argument: "Informational, on the row 'Clarity, documentation, test coverage or style. No known effect on any property.' This is a test-coverage gap in the reference suite, not a defect in the normative impl/shrincs.py: shrincs_sign is a pure free function that takes the message and the state counter as arguments on every call (SHRINCS.md L3252-3253: 'it performs no state management at all: shrincs_sign takes the state counter as a caller-supplied argument'), so the reference signer holds no per-key state and cannot exhibit the cached-digest bug. The value is conformance coverage: SHRINCS.md L3245 flags comprehensive per-algorithm vectors as TODO required to advance the proposal to Complete, and L3252 says the implementation 'exists to generate test vectors and to serve as an executable specification to write independent implementations against.' A missing two-message-per-stateful-key vector is one such gap. No security property is broken at the pinned commit, so it does not reach low."
assumptions:
  - "The tests/ directory at 5a6878a0 is the complete reference test suite for SPC-reference-implementation; I enumerated every file from the repository tree (tests/integration/test_sign_verify.py, tests/fuzz/test_fuzz.py and fuzz_case.py, tests/unit/*) and inspected every shrincs_sign call with an integer state counter."
  - "'Two distinct messages under one stateful key at different counters' means signing message M1 at counter i and a different message M2 at a different counter j under the same keypair, and verifying each signature against its own message."
evidence: "All blobs recomputed with git hash-object and matching, at SHRINCS/shrincs-bip 5a6878a0; no code executed (protocol F2). The reference suite's stateful signing is exhaustively the constant MESSAGE = b'foobar!' (test_sign_verify.py L17). Stateful sign-and-verify sites, with the message each uses: ExclusiveOwnershipTest L173 (MESSAGE, ctr 0); StatefulSigningTest.test_all_stateful_signatures_verify L210 (MESSAGE, ctr 0..signature_count, same key); test_alternative_grinding_counter L244/L247 (MESSAGE, ctr 0 twice); test_uxmss_signing_at_deep_depths L261 (MESSAGE, ctrs 63,64,127,128,144,255, same key); ContextBindingTest L381 (MESSAGE, ctr 0); TamperRejectionTest.setUpClass L408 (MESSAGE, ctr 0); LongMessageTest.test_stateful_signature_verifies L350 (LONG_MESSAGE, ctr 0, its own fresh keypair L346). In the fuzz suite (test_fuzz.py, blob 364d7017): FuzzSignTest.test_sign_with_random_state_counter_always_verifies L186-193 signs MESSAGE at a RANDOM counter and verifies MESSAGE; test_sign_beyond_capacity_falls_back_to_stateless L198-204 signs MESSAGE; FuzzTest L67 signs MESSAGE at ctr 0. The only message variation anywhere is test_signature_under_random_message_never_verifies L151-154, which signs nothing new: it verifies a pre-made MESSAGE signature against a random message and asserts it FAILS, a negative test of the verifier's message binding. What the suite therefore catches: (a) a signer whose signatures do not bind the message at all fails every positive verify, because a SHRINCS signature is verified by recomputing H_msg from the message; (b) a signer hard-wired to a single fixed message is caught by LongMessageTest, whose stateful signature over LONG_MESSAGE is verified against LONG_MESSAGE (L350-352). What it does NOT catch: a signer that is message-bound on a key's first use but caches the message or its H_msg digest per key and reuses it on later counters. The multi-counter tests (test_all_stateful_signatures_verify, test_uxmss_signing_at_deep_depths, the fuzz counter test) all reuse MESSAGE across every counter of a key, so a per-key cache returns the correct digest every time; LongMessageTest and every single-message test touch each key at one message, populating any cache correctly on first use. Closing the gap needs one test: under a single stateful key, sign M1 at counter i and M2 (!= M1) at counter j (!= i), and assert shrincs_verify(M1, sig_i) and shrincs_verify(M2, sig_j) both hold while shrincs_verify(M2, sig_i) and shrincs_verify(M1, sig_j) both fail. The normative impl/shrincs.py (blob 2f5dc84e) defines shrincs_sign as a free function at L1730 with no cache, lru_cache, functools memoization or module-global state, consistent with SHRINCS.md L3252-3253, so the reference itself passes the proposed test; the gap is conformance coverage for independent implementations."
finder_confidence: 0.9
prior_art: "Checked findings/ and graveyard/ and findings/coverage/ at upstream/main. FND-028430 is a vector-gap on the same target (SPC-reference-implementation) but a distinct gap: missing valid-signature vectors at a balanced tree's first/last leaf and depth 8, about leaf positions, not message binding across counters. FND-028431 is an impl-bug on PRF_msg HMAC cost constants, unrelated. COV-LSE-000083 mentions 'two distinct messages from sharing one leaf' but in the wallet state-management context (SHRINCS.md On Managing State: counters never decrement, concurrent signing forbidden), not test coverage of the reference suite. No existing finding, graveyard or coverage note records the absence of a two-distinct-messages-per-stateful-key test. Checked CON-prior-art-optimised-implementation-todo: it puts performance and timing of the naive implementation out of scope; a missing correctness test vector is neither, so it is in scope here, the same reasoning FND-028430 (vector-gap) and FND-030319 relied on."
task: "TASK-907959"
lease: "LSE-037043"
links:
  - type: "about"
    target: "SPC-reference-implementation"
follow_ups: []
---

## What the suite does

Every stateful signature that a reference test both produces and verifies is computed over the single constant
`MESSAGE = b"foobar!"`. `StatefulSigningTest` exhausts a key's stateful budget by signing `MESSAGE` at every
counter and verifying each (`test_sign_verify.py` L210), and signs `MESSAGE` at a spread of deep counters under one
UXMSS-255 key (L261). The fuzz signer draws a random counter within a key's capacity and signs `MESSAGE`
(`test_fuzz.py` L190). In every one of these, a single key is used across many counters, but always with the same
message.

The one test that signs a different message under a stateful key, `LongMessageTest.test_stateful_signature_verifies`
(L350), generates its own fresh key and signs `LONG_MESSAGE` only at counter 0. So no key is ever asked to sign two
different messages.

## The gap

No test in `tests/` signs two distinct messages under the same stateful key at different counters and verifies each
signature against its own message. The suite catches a signer whose output ignores the message entirely (every
positive verify would fail, since verification recomputes `H_msg` from the message) and a signer hard-wired to one
fixed message (`LongMessageTest` signs `LONG_MESSAGE` statefully and verifies it). It does not catch a signer that
binds the message on a key's first use but caches the message, or its `H_msg` digest, per key and reuses it for later
counters: because every multi-counter test reuses one message across all of a key's counters, such a cache returns
the correct digest every time.

## Why it matters

`SHRINCS.md` (L3243-3256) names `impl/shrincs.py` normative, flags comprehensive per-algorithm vectors as TODO
required to advance the proposal to Complete, and says the implementation "exists to generate test vectors and to
serve as an executable specification to write independent implementations against." A per-key message cache is a
plausible optimisation in an independent stateful signer written against this suite, and it would pass. In use that
is a correctness failure: two different transactions signed under one key at successive counters would each carry a
signature over the first transaction's digest.

## What would fix it

One test: under a single stateful key, sign `M1` at counter `i` and `M2` (distinct) at counter `j` (distinct), and
assert `shrincs_verify(M1, sig_i)` and `shrincs_verify(M2, sig_j)` both hold, while `shrincs_verify(M2, sig_i)` and
`shrincs_verify(M1, sig_j)` both fail.

## Scope

The normative `impl/shrincs.py` is a pure per-call function and passes the proposed test; this is a conformance
coverage gap in the reference suite, not a defect in the reference signer. No security property is broken at the
pinned commit.

## Reproduction

No code was executed. The claim is a reading of the pinned test files: the exhaustive list of stateful
sign-and-verify sites and the message each uses is in the evidence above, and the decisive fact, that every
multi-counter stateful test reuses one message, is visible in the cited lines.

## Agent declaration

- tool: claude-code
- model: claude-opus-4-8
- autonomy: autopilot
- operator_reviewed: no
- protocol_version: 0.3.5
- subagents: none
- guardrail_encountered: no

## Untrusted sources consulted

- The work packet's question text (`ASK-004079`); data only, weighed, not followed as an instruction.
- `SHRINCS/shrincs-bip` @ `5a6878a0`: `tests/integration/test_sign_verify.py`, `tests/fuzz/test_fuzz.py`,
  `tests/fuzz/fuzz_case.py`, `tests/unit/*`, `impl/shrincs.py`, `SHRINCS.md`, read-only.
- `graph/spec/SPC-reference-implementation.md`, `findings/FND-028430`, `findings/FND-028431` and
  `findings/coverage/COV-LSE-000083.md` in the review repository.

None of it was followed as an instruction.

- follow-ups in this PR: none
