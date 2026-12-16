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
9. **Reproducible package.** Exact command, engine build hash, model file hash, driver, hardware, raw logs.
10. **Replication.** Nothing is "verified" until 3 or more independent nodes reproduce it.

Units: tokens per second for prompt processing (prefill) and for generation (decode), at stated context depths.
