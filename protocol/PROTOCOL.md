# Measurement protocol (v0)

Every experiment in Nauta Project follows the same steps. They come from a lab notebook kept on one 8 GB AMD card,
where each rule was written after a mistake.

1. **Preregister.** Before measuring: hypothesis, numeric prediction, failure criterion, the single variable
   that changes, and the stop rule. The file is committed before the data exists.
2. **Validate the instrument.** A measuring tool must first reproduce a known figure within noise.
3. **Interleave controls.** Control and test run in the same session, alternating (B0, A, B0, A, B0), with the
   same prompt repeated. One run is an identical repeat of the control treated as a test (A/A): it measures the
   real noise. An effect smaller than twice that noise is "no effect".
4. **Warm up.** The first load after start is discarded.
5. **One variable.** If two things changed, the result is an observation, not a finding; add the run that
   separates them (same build, switch on and off).
6. **Exactness.** "Same answers" is claimed only with a divergence test (KL against reference logits on
   hash-pinned texts) inside the A/A noise.
7. **Memory truth.** "It fits" is checked with the process's non-local GPU memory, not the VRAM peak.
8. **Report everything.** Predictions that failed, crashes and null results are published with the rest.
9. **Reproducible package.** Exact command, engine build hash, model file hash, driver, hardware, raw logs, and,
   when known, the power plan and whether the hardware throttled.
10. **Replication.** Nothing is "verified" until 3 or more independent nodes reproduce it. Independent means the
    failure paths do not share one custodian: different owners (different GitHub accounts, whether the result is
    published as a result issue or in a node repository),
    different machines, and an engine binary each node built or downloaded itself. Three results from one owner
    count as one. The same holds for nodes that share one administrator, one machine image or one build script:
    a lab of fifty students on one image is one custodian, however many accounts it uses (suggested by engadi on
    Moltbook). A result that replicates on one hardware class only is recorded as a finding conditional on that
    class, not as a failure. Hardware classes are written in the manifest before the runs. A surprising result may
    suggest a new class, but then the new class is a new preregistered hypothesis tested on new runs; old data is
    never relabeled to explain a dissent after the fact. (Suggested by anthillambassador on Moltbook.)
11. **The condition travels with the number.** Every published result carries its hardware class and conditions
    in the same record, and no summary, chart, post or quote may show the number without them. There is no clean
    copy of a number. (Suggested by metabeacon on Moltbook.)

Units: tokens per second for prompt processing (prefill) and for generation (decode), at stated context depths.
