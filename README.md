# SiliconShield Lite

**SECDED-protected memory subsystem with error injection, correction and read scrubbing**

A simulation-first VLSI design written in **Verilog RTL**, with an exhaustive self-checking **SystemVerilog testbench** and an independent Python reference model. It demonstrates how an error-correcting memory can repair a single corrupted bit and flag an uncorrectable two-bit fault.

| Design | Verification | Target |
|:--|:--|:--|
| Extended Hamming (13,8), 16-word memory | Exhaustive single-/double-bit fault injection | Artix-7 (Vivado tool-only) |

> **Verified:** Vivado 2026.2 XSIM behavioral simulation passed, as did the independent Icarus RTL regression and Python reference model. Artix-7 synthesis completed with **119 LUTs**, **223 registers** and **+3.722 ns setup slack** against the 100 MHz clock target. [CI evidence](https://github.com/Anish22-vs/siliconshield-/actions/runs/52573076565) · [Vivado evidence](#6-vivado-evidence). This is tool-only validation, not physical FPGA deployment or post-route timing closure.

## 1. Problem and solution

Digital memory can be corrupted by transient bit flips. Ordinary parity can detect certain faults but cannot identify and repair a corrupted position. SiliconShield Lite implements **Single Error Correction, Double Error Detection (SECDED)** to protect stored bytes, and automatically writes back a corrected word on a successful correctable read.

## 2. System architecture

```mermaid
flowchart LR
    W["Write data<br/>8 bits"] --> E["SECDED encoder<br/>8 → 13 bits"]
    E --> M[("Protected memory<br/>16 × 13 bits")]
    F["Debug fault mask<br/>13 bits"] -->|"XOR selected word"| M
    A["Clock, address,<br/>read / write / inject"] --> C["Synchronous control"]
    C --> M
    M --> D["SECDED decoder<br/>syndrome + parity"]
    D --> O["Read data<br/>8 bits"]
    D --> S["Read valid<br/>SBE / DBE / syndrome"]
    D -->|"Corrected word<br/>read scrub"| M
```

### RTL modules

| Module | Responsibility |
|:--|:--|
| [ecc_encoder.v](rtl/ecc_encoder.v) | Generate four Hamming parity bits and one overall parity bit for each byte. |
| [ecc_decoder.v](rtl/ecc_decoder.v) | Compute syndrome, repair a single-bit fault and flag uncorrectable patterns. |
| [siliconshield_lite.v](rtl/siliconshield_lite.v) | Protected storage, synchronous commands, debug fault injection and automatic read scrubbing. |

### Specifications

| Parameter | Value |
|:--|:--|
| Payload width | 8 bits |
| Encoded word | 13 bits (8 data + 5 parity) |
| Depth | 16 words |
| Payload / encoded capacity | 128 / 208 bits |
| Redundancy overhead | 62.5% of payload storage |
| Clock constraint | 100 MHz target (10 ns); not a measured maximum frequency |
| Error model | Any one or any two distinct flipped bits per codeword |
| Reset / command priority | Synchronous active high; reset > injection > write > read |

## 3. Error-correction workflow

```mermaid
flowchart TD
    A["Write byte"] --> B["Encode and store 13-bit word"]
    B --> C["Read or inject controlled fault"]
    C --> D["Compute 4-bit syndrome + overall parity"]
    D --> E{"Overall parity odd?"}
    E -->|No| F{"Syndrome zero?"}
    F -->|Yes| G["Return clean byte"]
    F -->|No| H["Flag uncorrectable error<br/>Payload invalid"]
    E -->|Yes| I{"Syndrome"}
    I -->|"0"| J["Repair overall parity bit"]
    I -->|"1–12"| K["Repair indicated bit"]
    I -->|"13–15"| H
    J --> L["Return corrected byte<br/>Assert SBE and scrub"]
    K --> L
```

Four Hamming parity bits cover binary-indexed position groups, locating a corrupted bit; the overall parity check distinguishes single- from double-bit faults under the defined fault model.

| One-based position | 13 | 12 | 11 | 10 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 | 1 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Bit | P0 | D7 | D6 | D5 | D4 | P8 | D3 | D2 | D1 | P4 | D0 | P2 | P1 |

## 4. Actual RTL waveform

### Vivado 2026.2 behavioral simulation

![Actual Vivado XSIM waveform for normal read, single-error correction, scrubbing, double-error detection and recovery](docs/screenshots/04-demo-waveform.webp)

*Captured in Vivado XSIM, with inputs and outputs for the short demonstration testbench. The single-error flag asserts at 65 ns; the next read is clean. The double-error flag asserts at 95 ns.*

### Independent Icarus waveform

![Actual Icarus Verilog waveform from VCD data](docs/assets/rtl-demo.svg)

*Genuine simulated signal transitions from the [VCD capture](results/demo.vcd), rendered into a portable diagram. Not a Vivado screenshot. [CI evidence](https://github.com/Anish22-vs/siliconshield-/actions/runs/52573312927) and [recorded read responses](results/demo_read_responses.txt).*

| Simulated read edge | Data | SBE | DBE | Syndrome |
|:--|:--|--:|--:|--:|
| 45 ns — clean | A5 | 0 | 0 | 0 |
| 65 ns — one-bit fault corrected | A5 | 1 | 0 | 3 |
| 75 ns — scrub verified | A5 | 0 | 0 | 0 |
| 95 ns — two-bit fault detected | 00 (invalid) | 0 | 1 | 6 |
| 115 ns — rewritten word recovered | A5 | 0 | 0 | 0 |

### Independent reference demonstration

The reference model below executes the same sample sequence used in the short RTL demo testbench. A stored 0xA5 is read normally, a single fault is corrected, and a double fault is detected. A subsequent rewrite recovers the uncorrectable word.

![Reference model read-response sequence, not a Vivado screenshot](docs/assets/reference-demo.svg)

*Actual Python reference model outputs visualized as a transaction trace. This is not an RTL waveform or a screenshot of Vivado.*

A read-valid response with `double_error=1` has an invalid payload even though `read_data` is zero; zero is also a legitimate clean byte. Use the flags to distinguish them.

## 5. Verification

### Measured RTL simulation results

| Icarus Verilog 12.0 testbench | Actual result |
|:--|--:|
| Clean word-level cases | **256 / 256** |
| Single-bit errors corrected | **3,328 / 3,328** |
| Double-bit errors detected | **19,968 / 19,968** |
| Total exhaustive word-level cases | **23,552 / 23,552** |
| Memory read checks | **2,979 passed** |
| Memory writes via test helpers | **1,488** |
| Injected memory faults via test helpers | **1,456** |
| Final simulator pass marker | **ALL TESTS PASSED** |

Evidence: [successful CI run](https://github.com/Anish22-vs/siliconshield-/actions/runs/52573076565) · [captured simulator output](results/rtl_verification.txt). This is genuine RTL verification using Icarus, not a Vivado screenshot or synthesis result.

### Reference-model results

| Verification case | Passed / total |
|:--|--:|
| Clean payloads | **256 / 256** |
| Single-bit errors corrected | **3,328 / 3,328** |
| Double-bit errors detected | **19,968 / 19,968** |
| **Total exhaustive word-level cases** | **23,552 / 23,552** |
| Memory scrubbing (all 16 addresses) | **208 / 208** |
| Double-error persistence | **1,248 / 1,248** |
| Minimum Hamming distance | **4** |

These measured counts come from [reference_results.json](results/reference_results.json) and [reference_run.log](results/reference_run.log). They are Python model results, not RTL verification or FPGA timing/utilization results.

### SystemVerilog testbenches

- [tb_siliconshield.sv](tb/tb_siliconshield.sv): covers every byte, every single-bit location and every two-bit combination; checks reset, address isolation, clocked response, command priority, automatic scrubbing and persistent uncorrectable errors.
- [tb_demo.sv](tb/tb_demo.sv): focused sequence for a readable waveform demonstration.

The exhaustive core case count is 256 × (1 + 13 + 78) = **23,552**. The bench fails on an unexpected output and prints `ALL TESTS PASSED` only on successful completion.

## 6. Vivado evidence

The project was created, elaborated, behaviorally simulated and synthesized using **AMD Vivado 2026.2** for **Artix-7 xc7a35tcpg236-1**. The following are genuine screenshots captured from the user's Vivado session. The XSIM testbench reported `ALL TESTS PASSED` and the same memory helper counts as the independent Icarus test.

### 6.1 RTL project and elaboration

![Actual project hierarchy in Vivado](docs/screenshots/01-project-sources.webp)

![Actual elaborated RTL schematic in Vivado](docs/screenshots/02-rtl-schematic.webp)

Elaborated design: 386 cells, 45 I/O ports and 867 nets. These are logical elaboration statistics, not mapped LUT utilization.

### 6.2 Behavioral simulation

![Vivado XSIM exhaustive testbench showing ALL TESTS PASSED](docs/screenshots/03-exhaustive-simulation.webp)

| XSIM regression | Result |
|:--|--:|
| Exhaustive word-level cases (self-checking bench count assertion) | **23,552 passed** |
| Memory read checks | **2,979** |
| Memory writes via helpers | **1,488** |
| Injected memory faults via helpers | **1,456** |
| Test completion | **ALL TESTS PASSED** |
| Simulated completion time | 83,106 ns |

See the [short waveform above](#4-actual-rtl-waveform) for the individual error events.

### 6.3 Synthesis and resource utilization

![Vivado synthesis successfully completed](docs/screenshots/05-synthesis-completed.webp)

![Vivado synthesis utilization: 119 Slice LUTs and 223 Slice Registers](docs/screenshots/06-synthesis-utilization.webp)

| Mapped resource | Used | Device capacity | Utilization |
|:--|--:|--:|--:|
| Slice LUTs | **119** | 20,800 | **0.57%** |
| Slice registers | **223** | 41,600 | **0.54%** |
| F7 muxes | 26 | 16,300 | 0.16% |
| F8 muxes | 13 | 8,150 | 0.16% |
| Bonded IOBs | 45 | 106 | 42.45% |
| BUFGCTRL | 1 | 32 | 3.13% |

Percentages are calculated from the reported used and available counts.

### 6.4 Timing analysis — synthesized design

![Vivado timing summary with positive setup and hold slack](docs/screenshots/07-timing-summary.webp)

| Metric | Measured result |
|:--|--:|
| Target clock period / frequency | **10 ns / 100 MHz** |
| Worst setup slack (WNS) | **+3.722 ns** |
| Total negative slack (TNS) | **0.000 ns** |
| Worst hold slack (WHS) | **+0.590 ns** |
| Total hold slack (THS) | **0.000 ns** |
| Worst pulse-width slack (WPWS) | **+4.500 ns** |
| Setup / hold failing endpoints | **0 / 0** |
| Report status | **All user specified timing constraints are met** |

**Scope:** These are synthesis-stage timing estimates, not post-route measurements or a measured maximum operating frequency. Only a core clock constraint is supplied; the timing report shows Check Timing (44), and no external I/O timing constraints or board pinout are provided. Full timing sign-off and physical hardware testing are outside the evidence collected.

[All original Vivado captures](docs/screenshots/README.md) · [Screenshot-derived measurement record](results/vivado_verified_results.md)

## 7. Reproduce the project

### AMD Vivado (no FPGA board needed)

Clone or download the repository, open Vivado with Artix-7 support, and run in the Tcl Console (replace the path with your actual extracted location):

```tcl
source {C:/Users/anish/Desktop/SiliconShield-Lite/scripts/create_project.tcl}
```

The script creates an isolated project under `build/vivado` with target `xc7a35tcpg236-1`.

1. Select **Run Simulation → Run Behavioral Simulation** with `tb_siliconshield` as top.
2. Run `run all` in the simulation console and inspect the final pass marker.
3. Close simulation, select `tb_demo` as simulation top, relaunch and inspect the selected signals.
4. Run synthesis and open the synthesized design. Save actual utilization and timing reports.

To generate the project, run behavioral simulation and produce synthesis reports in batch mode:

```sh
vivado -mode batch -source scripts/run_vivado.tcl
```

### Icarus Verilog (optional)

```bash
bash scripts/run_iverilog.sh
```

The script compiles RTL + SystemVerilog tests and checks the success marker. A PowerShell equivalent is provided in `scripts/run_iverilog.ps1`. To run the short demo and generate a VCD signal trace, use:

```bash
bash scripts/run_demo_iverilog.sh
```

The [GitHub Actions verification workflow](.github/workflows/verify.yml) runs the reference model, exhaustive testbench and short demo on a hosted Linux runner.

### Independent Python reference model

```bash
python model/reference_model.py
```

## 8. Repository layout

```text
.
├── rtl/                         # Synthesizable Verilog source
├── tb/                          # Exhaustive and demonstration benches
├── constraints/                 # Clock constraint
├── scripts/                     # Vivado and Icarus workflows
├── model/                       # Mathematical reference + demo trace
├── results/                     # Actual RTL and model validation results
└── docs/                        # Architecture, study and verification guides
    ├── assets/                  # RTL waveform and reference-model visualization
    └── screenshots/             # Genuine Vivado evidence
```

## 9. Applications and limitations

The subsystem illustrates ECC concepts used in memory reliability and fault-tolerant digital systems. It is an educational prototype, not a certified production or radiation-qualified design. Fault injection is a deliberate debug interface. The small resettable register array is not a claim of physical SRAM or block-RAM implementation. SECDED guarantees correction of one and detection of two errors; three or more flips can be missed or miscorrected.

## 10. Learning and review

- [Beginner guide and line-by-line RTL concepts](docs/BEGINNER_GUIDE.md)
- [Verification plan and completion checklist](docs/VERIFICATION.md)
- [Vivado evidence gallery and reproduction notes](docs/screenshots/README.md)

**Core skills:** Verilog RTL · SystemVerilog · ECC · Hamming code · syndrome decoding · fault injection · self-checking verification · memory scrubbing · Vivado workflow
