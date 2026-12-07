# KSR-96 — negative, null and failed results

Published with the same weight as the positive results.

1. **H8 — no transfer to an unseen constructor.** `FULL_G2` scores 0.00 on
   Möbius, exactly equal to the frozen base. Its signature bucket `rational`
   never appeared in development, so the learned selector has no preference and
   the constructor sits outside the two-attempt budget. Effect +0.000, Holm
   p = 1.00, decision `IDENTICAL`.

2. **H4 — the learned selector is inferior to a human rule.** `FULL_G2` 0.800
   vs `HUMAN_DESIGNED` 1.000, effect −0.200, decision `INFERIOR`. The system
   does not beat a competent hand-written bucket→constructor mapping at G2.

3. **D1 — diagnosis alone is a net cost.** `FULL_G1` (diagnosis + synthesis, no
   learned selector) 0.400 vs `NO_DIAGNOSIS` 0.600, effect −0.200, decision
   `NEGATIVE`. The signature consumes one of three evaluations and buys less
   than it costs until a learned mapping exists.

4. **Compounding saturates.** The G2 progress curve reaches 1.000 at generation
   4 and stays there. The late−early gain (+0.370) is a single learning step,
   not open-ended compounding. `NO_DIAGNOSIS` is flat at 1.000 on the same
   probe, so the gain is relative to the frozen and diagnosis-only arms, not an
   absolute advantage over the strongest non-recursive baseline.

5. **Level E is not established.** G3 is a one-bit selection among four
   human-supplied update rules. It is a narrow second-order gain, not an
   open-ended improver-of-the-improver.

6. **The compute controls are weak by construction.** `COMPUTE_MATCHED` and
   `DOUBLE_COMPUTE` spend more evaluations on the frozen affine process, which
   cannot express a nonlinear map. They are ceiling tests, not serious
   competitors. `NO_DIAGNOSIS` and `RANDOM_INVENT` are the informative controls.

7. **The random-permutation gate passes trivially.** Zero false inventions on
   480 random permutations because the constructor families cannot fit random
   data. A harder adversarial generator is still needed.

8. **No external review, no independent reproduction.** Both counts are zero.
   The correct milestone is `READY FOR INDEPENDENT REVIEW`.

9. **No OMEGA seal.** None was requested or allocated. The local integrity
   signature is not an OMEGA seal.
