# Verification and evidence checklist

## Design decisions
- Fixed shortened extended Hamming (13,8), even parity.
- Register-based 16 x 13-bit memory with one clock.
- Synchronous reset; read response registered; debug XOR mask.
- Automatic correction write-back upon a correctable read.
- Double-error response flags invalid payload, leaves memory unchanged.

## Coverage plan
| Test | Expected checks | Status at packaging |
|---|---:|---|
| Encoder mapping vs independent reference | 256 payloads | RTL pending |
| No fault | 256 | Python pass; RTL pending |
| One flipped codeword bit | 3,328 | Python pass; RTL pending |
| Two distinct flipped codeword bits | 19,968 | Python pass; RTL pending |
| Single error / second read scrub across every address | 208 injected cases | Python pass; RTL pending |
| Double error persists across every address | 1,248 injected cases | Python pass; RTL pending |
| Reset initializes all words | 16 locations (twice) | RTL pending |
| Unique payloads / address isolation | 16 locations | Python pass; RTL pending |
| Command collision priority and idle status | Directed | RTL pending |
| Minimum Hamming distance | 4 | Python pass |
| Behavioral RTL compile and run | ALL TESTS PASSED log | RTL pending |
| Vivado synthesis and estimated timing | Actual report files | Pending |

Python memory coverage is a separate transaction-level model, not clocked
RTL verification. Exhaustive one-/two-bit coverage assumes precisely those
fault weights; it does not imply branch, toggle, functional or code coverage
for every possible input/control sequence.

## What to capture for your portfolio

1. Vivado source tree showing the three design files and two benches.
2. RTL analysis schematic.
3. Exhaustive simulation console showing the actual pass marker and counts.
4. Waveform of tb_demo showing clean read, corrected single error, scrub,
   detected double error and rewrite recovery.
5. Synthesis utilization report (LUTs, registers, other inferred resources).
6. Synthesis/post-route timing report with the actual part, clock, WNS and
   timing stage clearly identified.
7. In GitHub README keep measured results separate from model expectations.

Do not report "100% coverage" without a formal definition and coverage
measurement. You may report all 23,552 specified word-level cases passed
after the RTL testbench actually succeeds. No hardware tested claims.

## Completion sign-off (fill after your actual tool runs)

- [ ] Vivado version: __________
- [ ] Device: __________
- [ ] Simulation pass log saved: __________
- [ ] Demo waveform screenshot: __________
- [ ] Synthesis status: __________
- [ ] LUT / FF counts: __________
- [ ] Timing stage: synthesis / implementation
- [ ] Target clock: __________
- [ ] WNS: __________
- [ ] Document limitations; no physical FPGA claimed.
- [ ] Able to explain all three modules without assistance.
