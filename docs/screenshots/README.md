# Vivado evidence checklist

A genuine Icarus RTL waveform is available in [the captured VCD](../../results/demo.vcd) and [its rendered plot](../assets/rtl-demo.svg). No genuine SiliconShield Lite Vivado screenshots have been captured yet.
Run the supplied Vivado project on an installed copy of Vivado, then use the
following checklist. Do not use screenshots from another project or mockups.

| Filename to add | Capture |
|---|---|
| `01-project-sources.png` | Sources window showing the three RTL modules and both testbenches. |
| `02-rtl-schematic.png` | Open Elaborated Design → Schematic; show encoder, protected memory, decoder. |
| `03-exhaustive-simulation.png` | Behavioral simulation of `tb_siliconshield`: final test counts and `ALL TESTS PASSED`. |
| `04-demo-waveform.png` | `tb_demo`: write A5, clean read, single error, scrubbed read, double error, recovery. |
| `05-synthesis-utilization.png` | Actual synthesized design utilization from the chosen Artix-7 part. |
| `06-timing-summary.png` | Actual timing summary, target clock, WNS and timing stage. |

For the waveform, show `clk`, `write_en`, `read_en`, `inject_en`,
`fault_mask`, `addr`, `write_data`, `read_valid`, `read_data`,
`single_error`, `double_error` and `syndrome`. Display data and masks
in hexadecimal and flag signals in binary. Zoom to the entire demo sequence.

Add the captures here and update the main README with Markdown image links to
the actual filenames. Include real measured values and tool/device version.
A synthesis report is not post-route timing or a physical hardware test.
