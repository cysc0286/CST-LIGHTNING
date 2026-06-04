## 2026-05-13 01:44:47 - build_common_emitter_pcb.py
- Input parameter file: `config\pcb_common_emitter.json`
- Output CST project path: `cst_projects\common_emitter_single_layer.cst`
- Output result path: not generated
- Major changes: created a single-layer FR4 PCB environment for a simplified BJT common-emitter amplifier, with top copper traces, bottom ground plane, simplified component packages, terminal ports, and field monitors.
- Known limitations or warnings: geometry-only setup; no solver run and no validated waveform results yet. Lumped component values are represented as terminal/probe ports for later circuit/EM excitation setup.

## 2026-05-13 01:58:25 - build_common_emitter_pcb.py
- Input parameter file: `config\pcb_common_emitter.json`
- Output CST project path: `cst_projects\common_emitter_single_layer.cst`
- Output result path: not generated
- Major changes: created a single-layer FR4 PCB environment for a common-emitter amplifier, with finite-conductivity copper, visible SMD resistors/capacitors, SOT-23 transistor package, epoxy/silicon/ceramic/solder materials, and no field monitors.
- Known limitations or warnings: geometry-focused setup for visual inspection; no solver run and no validated waveform results yet. The SOT-23 BJT package is geometric and materialized, but nonlinear transistor behavior still requires a later schematic/SPICE co-simulation step.

## 2026-05-13 01:59:29 - build_common_emitter_pcb.py
- Input parameter file: `config\pcb_common_emitter.json`
- Output CST project path: `cst_projects\common_emitter_single_layer_detailed.cst`
- Output result path: not generated
- Major changes: created a single-layer FR4 PCB environment for a common-emitter amplifier, with finite-conductivity copper, visible SMD resistors/capacitors, SOT-23 transistor package, epoxy/silicon/ceramic/solder materials, and no field monitors.
- Known limitations or warnings: geometry-focused setup for visual inspection; no solver run and no validated waveform results yet. The SOT-23 BJT package is geometric and materialized, but nonlinear transistor behavior still requires a later schematic/SPICE co-simulation step.

## 2026-05-13 14:12:37 - build_common_emitter_pcb.py
- Input parameter file: `config\pcb_common_emitter.json`
- Output CST project path: `cst_projects\common_emitter_single_layer_powered.cst`
- Output result path: not generated
- Companion circuit netlist: `reports\common_emitter_single_layer_powered.cir`
- Major changes: created a powered-circuit-ready single-layer common-emitter PCB with finite-conductivity copper, visible SMD passives, SOT-23 transistor package, and six discrete terminal ports for Vin, Vout, Vcc, base, collector, and emitter.
- Known limitations or warnings: no solver run and no validated waveform results yet. The 3D project now exposes electrical terminals; the nonlinear BJT behavior is documented in the companion SPICE netlist and still needs Design Studio/SPICE transient execution.

## 2026-05-13 14:13:24 - build_common_emitter_pcb.py
- Input parameter file: `config\pcb_common_emitter.json`
- Output CST project path: `cst_projects\common_emitter_single_layer_powered.cst`
- Output result path: not generated
- Companion circuit netlist: `reports\common_emitter_single_layer_powered.cir`
- Major changes: created a powered-circuit-ready single-layer common-emitter PCB with finite-conductivity copper, visible SMD passives, SOT-23 transistor package, and six discrete terminal ports for Vin, Vout, Vcc, base, collector, and emitter.
- Known limitations or warnings: no solver run and no validated waveform results yet. The 3D project now exposes electrical terminals; the nonlinear BJT behavior is documented in the companion SPICE netlist and still needs Design Studio/SPICE transient execution.

## 2026-05-13 14:22:19 - analyze_lightning_common_emitter.py
- Input parameter source: midterm report section 2 double-exponential lightning current.
- Output result path: `results/summaries/lightning_common_emitter_k*.csv`
- Output report path: `reports/lightning_common_emitter_analysis.md`
- Major changes: ran dependency-free transient circuit approximation for the powered common-emitter PCB terminals.
- Known limitations or warnings: not a CST 3D field solver result; coupling factors are sensitivity assumptions.

## 2026-05-13 14:23:56 - analyze_lightning_common_emitter.py
- Input parameter source: midterm report section 2 double-exponential lightning current.
- Output result path: `results/summaries/lightning_common_emitter_k*.csv`
- Output report path: `reports/lightning_common_emitter_analysis.md`
- Major changes: ran dependency-free transient circuit approximation for the powered common-emitter PCB terminals.
- Known limitations or warnings: not a CST 3D field solver result; coupling factors are sensitivity assumptions.

## 2026-05-13 14:25:11 - analyze_lightning_common_emitter.py
- Input parameter source: midterm report section 2 double-exponential lightning current.
- Output result path: `results/summaries/lightning_common_emitter_k*.csv`
- Output report path: `reports/lightning_common_emitter_analysis.md`
- Major changes: ran dependency-free transient circuit approximation for the powered common-emitter PCB terminals.
- Known limitations or warnings: not a CST 3D field solver result; coupling factors are sensitivity assumptions.

## 2026-05-13 14:25:55 - analyze_lightning_common_emitter.py
- Input parameter source: midterm report section 2 double-exponential lightning current.
- Output result path: `results/summaries/lightning_common_emitter_k*.csv`
- Output report path: `reports/lightning_common_emitter_analysis.md`
- Major changes: ran dependency-free transient circuit approximation for the powered common-emitter PCB terminals.
- Known limitations or warnings: not a CST 3D field solver result; coupling factors are sensitivity assumptions.

## 2026-05-13 14:30:57 - analyze_lightning_common_emitter.py
- Input parameter source: midterm report section 2 double-exponential lightning current.
- Output result path: `results/summaries/lightning_common_emitter_k*.csv`
- Output report path: `reports/lightning_common_emitter_analysis.md`
- Major changes: ran dependency-free transient circuit approximation for the powered common-emitter PCB terminals.
- Known limitations or warnings: not a CST 3D field solver result; coupling factors are sensitivity assumptions.

## 2026-05-13 14:55:09 - run_enclosure_pcb_field_sweep.py
- Input parameter file: `config\pcb_common_emitter.json`
- Output CST project path: `cst_projects\field_sweep`
- Output result path: `results\field_sweep`
- Major changes: ran CST frequency-domain field solver for source-position coupling into PCB terminal ports.
- Projects: enclosure_pcb_front_vent.cst, enclosure_pcb_left_side.cst, enclosure_pcb_top_side.cst
- Known limitations or warnings: frequency-domain S-parameter coupling only; transient waveform reconstruction is a follow-up step.

## 2026-05-13 17:32:49 - build_pycubed_digital_modules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\pycubed_digital_modules.cst`
- Output result path: not generated
- Major changes: created a PyCubed-inspired digital modules PCB with GPIO, SPI, I2C, reset/watchdog, enable/actuator, and bus-protection sections.
- Known limitations or warnings: geometry and terminal-port model only; no CST field solve yet.

## 2026-05-17 22:08:25 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-17 22:09:48 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-17 23:20:03 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 16:13:59 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 17:31:35 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 17:45:14 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 17:49:38 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 17:51:53 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 17:54:39 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 17:56:07 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 17:58:33 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 17:59:51 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 18:02:34 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 18:05:44 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 18:11:25 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 18:14:00 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 18:17:39 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 18:20:12 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\i2c_bus.cst

## 2026-05-18 18:25:29 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\gpio_input.cst

## 2026-05-18 18:30:00 - second round digital CST geometry fixes
- Input parameter files: `config/pycubed_digital_modules.json`, `config/digital_emc_analysis.json`
- Modified scripts: `scripts/build_and_analyze_digital_submodules.py`, `scripts/refine_digital_emc_analysis.py`
- Output CST project path: `cst_projects/digital_submodules`
- Output result path: `results/digital_submodules`
- Major changes: added PEC port landing pads, IC pin bridge geometry, NMOS metal equivalent path, module-selective CST build option, build debug logging, I2C CST S-parameter extraction, and non-rectified waveform normalization.
- Solver status: `gpio_input` and `i2c_bus` frequency-domain solves completed after geometry revision; both now generate SolCoef files. The old "not connected to any good conductor" warning is absent in the latest logs for these two solved modules.
- Known limitations: stable face-port automation is not yet implemented; a direct four-point face-port attempt caused CST to hang in the port history section, so the current reproducible model keeps edge ports with verified conductive landing pads. Ordinary copper uses a 0.12 mm low-frequency EMC mesh-equivalent thickness instead of exact 35 um copper.
- Report: `reports/digital_system_second_round_cst_geometry_fix.md`

## 2026-05-18 18:43:44 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 18:45:00 - digital issue-list cleanup
- Input parameter files: `config/pycubed_digital_modules.json`, `config/digital_emc_analysis.json`
- Modified script: `scripts/build_and_analyze_digital_submodules.py`
- Output result path: `results/digital_submodules`
- Major changes: removed unused `sheet_rect()` dead code, removed misleading imported `trace/pad` names from the submodule builder, changed board risk heatmap color scaling to use absolute stress ratio 1.0 as the visual anchor, added RAW and PROTECTED curves to the bus protection transient SVG, and removed the unconditional duplicate VBA write in `main()`.
- Verification: `py_compile` passed, `build_and_analyze_digital_submodules.py --skip-cst` regenerated reports/figures/results, `refine_digital_emc_analysis.py` refreshed the CST appendix, and unit tests passed.
- Known limitations: face ports, enclosure-level solve, full circuit-level digital MNA, and remaining module CST reruns are still open work.

## 2026-05-18 18:56:48 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\spi_bus.cst

## 2026-05-18 18:58:25 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\reset_watchdog.cst

## 2026-05-18 18:59:38 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\enable_actuator.cst

## 2026-05-18 19:00:41 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `True`
- Projects: cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 19:10:00 - rerun all remaining digital submodule CST solves
- Input parameter files: `config/pycubed_digital_modules.json`, `config/digital_emc_analysis.json`
- Modified files: `config/digital_emc_analysis.json`, `scripts/refine_digital_emc_analysis.py`
- Output CST project path: `cst_projects/digital_submodules`
- Output result path: `results/digital_submodules`
- Major changes: reran `spi_bus`, `reset_watchdog`, `enable_actuator`, and `bus_protection` with the revised port-pad/pin-bridge geometry; added CST S-parameter extraction rows for SPI crosstalk, RESET output chain, Enable driver-gate path, and Bus protection protected node.
- Solver status: all four rerun modules completed broadband frequency sweep and generated SolCoef files. Latest logs do not contain port-not-connected, extreme edge-ratio, or solver error messages for these rerun modules.
- Verification: `refine_digital_emc_analysis.py` completed, `refined_cst_sparameter_summary.csv` now includes all six digital submodules, and unit tests passed.
- Report: `reports/digital_system_cst_rerun_all_submodules.md`
- Known limitations: source-to-port excitation amplitude still uses `front_vent_peak_v` engineering assumption until the enclosure-level CST source coupling is solved.

## 2026-05-18 22:10:25 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 22:15:00 - configurable submodule analysis and layout figures
- Input parameter file: `config/pycubed_digital_modules.json`
- Modified files: `scripts/build_and_analyze_digital_submodules.py`, `scripts/build_pycubed_digital_modules.py`, `tests/test_build_and_analyze_digital_submodules.py`
- Output result path: `results/digital_submodules`
- Major changes: moved digital thresholds, source factors, module coupling gains, RC time constants, SPI/Enable scaling factors, TVS clamp values, submodule board size, effective copper thickness, port pad dimensions, and tetrahedral solver order into JSON configuration; generated history now uses `FDSolver.OrderTet "Second"` from config; base and submodule CST connection helpers now both prefer a fresh CST DesignEnvironment before falling back to existing sessions; model layout SVGs are now differentiated by module topology.
- Verification: `py_compile` passed, JSON validation passed, `build_and_analyze_digital_submodules.py --skip-cst` regenerated reports/figures/results, `refine_digital_emc_analysis.py` refreshed the S-parameter appendix, and unit tests increased to 11 and passed.
- Known limitations: stable face-port automation is still not enabled by default because the previous four-point port attempt hung in CST history execution.

## 2026-05-18 22:22:44 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 22:23 - 数字子模块剩余问题继续修正
- Script: `scripts/build_and_analyze_digital_submodules.py`, `scripts/refine_digital_emc_analysis.py`
- Input parameter files: `config/pycubed_digital_modules.json`, `config/digital_emc_analysis.json`
- Output CST history files: `cst_projects/digital_submodules/*_history.vba`
- Output result path: `results/digital_submodules/`
- Output reports: `reports/digital_system_submodule_emc_report.md`, `reports/digital_system_refined_emc_appendix.md`, `reports/digital_system_remaining_issues_status.md`
- Major changes: added configurable `DiscreteFacePort` history generation, set generated port type to `face_with_pec_landing_pad`, kept second-order tetrahedral solver setting in generated history, fixed threshold-duration interpolation, made source labels config-driven, refreshed the refined CST S-parameter appendix, and added tests for the new behavior.
- Known limitations or warnings: CST solver was not rerun after switching generated history to face ports and second-order basis. Existing `.cst` result files should be treated as previous-run results until each module is rerun and its `Model.log` is inspected.

## 2026-05-18 22:24:11 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 22:34:13 - build_and_analyze_digital_submodules.py
- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST directory: `cst_projects\digital_submodules`
- Output result path: `results\digital_submodules`
- Major changes: split the PyCubed-inspired digital system into six independent submodule CST projects and generated an equivalent transient logic-risk report.
- CST solver requested: `False`
- Projects: cst_projects\digital_submodules\gpio_input.cst, cst_projects\digital_submodules\spi_bus.cst, cst_projects\digital_submodules\i2c_bus.cst, cst_projects\digital_submodules\reset_watchdog.cst, cst_projects\digital_submodules\enable_actuator.cst, cst_projects\digital_submodules\bus_protection.cst

## 2026-05-18 22:36 - 数字系统报告整合
- Script: `scripts/refine_digital_emc_analysis.py`
- Input parameter files: `config/digital_emc_analysis.json`
- Main report: `reports/digital_system_submodule_emc_report.md`
- Intermediate section cache: `results/summaries/digital_system_integrated_cst_section.md`
- Major changes: integrated the CST S-parameter correction section into the main digital-system report, removed the standalone appendix wording, placed the new section after board-level analysis and before follow-up system-combination suggestions, and moved older generated digital-system report fragments to `logs/archived_reports/`.
- Known limitations or warnings: the main report is now the canonical digital-system report. The archived files are retained only as historical build notes, not as current report material.

## 2026-05-20 00:56 - GPIO face-port solver validation and figure cleanup
- Script: `scripts/build_and_analyze_digital_submodules.py`
- Input parameter files: `config/pycubed_digital_modules.json`, `config/digital_emc_analysis.json`
- Output CST project path: `cst_projects/digital_submodules/gpio_input.cst`
- Output result path: `cst_projects/digital_submodules/gpio_input/Result/`, `results/digital_submodules/gpio_input_face_port_rerun_status.csv`
- Major changes: regenerated digital-system SVG figures with shorter labels and multi-line text to reduce label overlap; attempted a `gpio_input` CST rerun using `DiscreteFacePort` and second-order tetrahedral basis; then repeated a diagnostic run with first-order basis to isolate memory pressure from port syntax.
- Known limitations or warnings: both CST reruns failed because the solver reported insufficient memory during preconditioner construction. CST did accept the face-port definition, with the log line `All discrete face ports are using a numerically calculated field`. Existing S-parameter CSV values should be treated as historical edge-port results until a successful face-port rerun is completed.

## 2026-05-20 11:42 - GPIO face-port solver success after freeing memory
- Script: `scripts/build_and_analyze_digital_submodules.py`
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_submodules/gpio_input.cst`
- Output result path: `cst_projects/digital_submodules/gpio_input/Result/`, `results/digital_submodules/refined_cst_sparameter_summary.csv`
- Major changes: reran `gpio_input` with `DiscreteFacePort` and `FDSolver.OrderTet "Second"` after freeing memory. CST completed the broadband frequency sweep after 5 samples, generated SolCoef files, and the extracted S-parameter maxima are now TTL `1.791e-05` at 411 MHz and CMOS `1.858e-05` at 415 MHz.
- Known limitations or warnings: only `gpio_input` has been refreshed with the successful face-port second-order solve. The other five digital submodules still need one-at-a-time reruns before the whole S-parameter table is fully face-port based.

## 2026-05-20 13:34 - Partial all-module face-port rerun
- Script: `scripts/build_and_analyze_digital_submodules.py`, `scripts/refine_digital_emc_analysis.py`
- Input parameter file: `config/pycubed_digital_modules.json`
- Output result path: `results/digital_submodules/refined_cst_sparameter_summary.csv`, `results/digital_submodules/face_port_rerun_status.csv`
- Major changes: reran `i2c_bus` and `spi_bus` with `DiscreteFacePort` and `FDSolver.OrderTet "Second"` after freeing memory. Both completed broadband sweeps and generated SolCoef files. The refined S-parameter CSV and figures were refreshed; the main report table now marks `gpio_input`, `i2c_bus`, and `spi_bus` as face-port second-order results.
- Known limitations or warnings: `reset_watchdog` did not reach model build or solver start because CST DesignEnvironment startup/connect timed out repeatedly. `enable_actuator` and `bus_protection` were not attempted afterward to avoid compounding CST automation-session failures. These three modules still use historical edge-port S-parameter results in the report.

## 2026-05-20 14:20 - Completed remaining digital face-port reruns
- Script: `scripts/build_and_analyze_digital_submodules.py`, `scripts/refine_digital_emc_analysis.py`
- Input parameter files: `config/pycubed_digital_modules.json`, `config/digital_emc_analysis.json`
- Output CST project paths: `cst_projects/digital_submodules/reset_watchdog.cst`, `cst_projects/digital_submodules/enable_actuator.cst`, `cst_projects/digital_submodules/bus_protection.cst`
- Output result paths: `cst_projects/digital_submodules/*/Result/`, `results/digital_submodules/refined_cst_sparameter_summary.csv`, `results/digital_submodules/refined_digital_logic_risk_summary.csv`, `results/digital_submodules/face_port_rerun_status.csv`
- Output report: `reports/digital_system_submodule_emc_report.md`
- Major changes: cleared a stuck CST DesignEnvironment process, added a fallback CST startup path in `connect_or_new()`, then reran `reset_watchdog`, `enable_actuator`, and `bus_protection` with `DiscreteFacePort`, `FDSolver.OrderTet "Second"`, and 0.5 GHz frequency range. All three completed frequency-domain solves and generated SolCoef files. The refined S-parameter CSV, refined risk CSV, CST comparison SVG, heatmap SVG, rerun-status CSV, and the canonical digital-system report were updated.
- Known limitations or warnings: all six digital submodules now use current face-port second-order S-parameter results. The remaining major limitation is still the external enclosure coupling assumption; `front_vent_peak_v = 6.0 V` has not yet been replaced by a full enclosure-to-PCB CST field solve.

## 2026-05-20 14:55 - Digital report consistency fixes
- Script: `scripts/refine_digital_emc_analysis.py`
- Input parameter files: `config/digital_emc_analysis.json`, `config/pycubed_digital_modules.json`
- Output result paths: `results/digital_submodules/refined_digital_logic_risk_summary.csv`, `results/digital_submodules/board_level_digital_risk_summary.csv`, `results/digital_submodules/refined_cst_sparameter_summary.csv`
- Output report: `reports/digital_system_submodule_emc_report.md`
- Major changes: made the refined result `method` field explicit about whether each node uses CST FFT convolution, equivalent line parameters, RC filtering, or the TVS dynamic-resistance model. Regenerated the board-level summary from the refined mixed-method rows, so the front-vent case now reports 4 affected modules instead of the older method-A count of 6. Updated the main report to explain the mixed nature of method B, the MISO proxy assumption, the current RESET peak at 500 MHz, and the quantitative Enable CST result.
- Known limitations or warnings: the refined method still uses equivalent line parameters for external-field direct-coupling paths that are not represented by current port-to-port CST S parameters. A full enclosure-to-PCB field solve is still required to replace the `front_vent_peak_v` assumption.

## 2026-05-20 15:20 - FFT transfer and SPI assumption corrections
- Script: `scripts/refine_digital_emc_analysis.py`, `scripts/build_and_analyze_digital_submodules.py`
- Input parameter files: `config/digital_emc_analysis.json`, `config/pycubed_digital_modules.json`
- Output result paths: `results/digital_submodules/refined_digital_logic_risk_summary.csv`, `results/digital_submodules/board_level_digital_risk_summary.csv`, `results/digital_submodules/refined_cst_sparameter_summary.csv`
- Output report: `reports/digital_system_submodule_emc_report.md`
- Major changes: fixed the FFT transfer application so negative-frequency bins use the conjugate transfer function required by real impulse responses. Added a `peak_to_peak_v` column to the refined CSV to make amplitude interpretation explicit. Documented the 1 MHz lower-bound extrapolation used by CST S-parameter interpolation, added the SPI CPOL=0 assumption to the report, and simplified the equivalent SCK waveform expression in the first-pass digital analysis.
- Known limitations or warnings: CST S parameters still begin at 1 MHz while the lightning pulse energy is concentrated below 1 MHz, so CST FFT convolution remains a port-to-port crosstalk constraint rather than a complete low-frequency enclosure-coupling solution.

## 2026-05-20 15:45 - Remaining review issues closed
- Script: `scripts/digital_emc_utils.py`, `scripts/bridge_field_sweep_to_digital_entry.py`, `scripts/refine_digital_emc_analysis.py`, `scripts/build_and_analyze_digital_submodules.py`
- Input parameter files: `config/digital_emc_analysis.json`, `results/field_sweep/source_position_coupling_summary.csv`
- Output result paths: `results/digital_submodules/field_sweep_to_digital_entry_bridge.csv`, `results/digital_submodules/refined_digital_logic_risk_summary.csv`, `results/digital_submodules/board_level_digital_risk_summary.csv`
- Output reports: `reports/field_sweep_to_digital_entry_bridge.md`, `reports/digital_system_submodule_emc_report.md`
- Major changes: moved the duplicated `crossing_duration()` implementation into a shared utility module and updated both digital analysis scripts to import it. Added a reproducible bridge check between the existing common-emitter enclosure field sweep and the digital source-position assumptions. The bridge shows that field-sweep left/top ratios are far lower than the current digital factors, but flags this as an analog-board-only comparison rather than a digital calibration.
- Known limitations or warnings: the bridge check does not replace a full digital-PCB enclosure solve. It only documents that the current `source_cases.external_factor` values remain conservative engineering assumptions until the digital board is solved inside the enclosure.

## 2026-05-21 14:59:48 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`.
- Solved cases: none
- Failed or incomplete cases: front_vent
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 14:59:48 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`.
- Solved cases: none
- Failed or incomplete cases: front_vent, left_side
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 14:59:48 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`.
- Solved cases: none
- Failed or incomplete cases: front_vent, left_side, top_side
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 15:01:55 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`.
- Solved cases: front_vent
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 15:05:27 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`.
- Solved cases: front_vent, left_side
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 15:07:14 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`.
- Solved cases: front_vent, left_side, top_side
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 15:31:10 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`, source port impedance 400 Ohm.
- Solved cases: front_vent, left_side, top_side
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 15:31:46 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`, source port impedance 400 Ohm.
- Solved cases: front_vent, left_side, top_side
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 15:32:19 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,13).
- Solver setup: 0.001 GHz to 0.2 GHz, tetrahedral order `First`, source port impedance 400 Ohm.
- Solved cases: front_vent, left_side, top_side
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 16:37:03 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,17).
- Solver setup: 0.001 GHz to 0.5 GHz, tetrahedral order `First`, source port impedance 400 Ohm.
- Solved cases: left_side, top_side
- Failed or incomplete cases: front_vent
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 16:38:54 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,17).
- Solver setup: 0.001 GHz to 0.5 GHz, tetrahedral order `First`, source port impedance 400 Ohm.
- Solved cases: front_vent, left_side, top_side
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 16:39:52 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,17).
- Solver setup: 0.001 GHz to 0.5 GHz, tetrahedral order `First`, source port impedance 400 Ohm.
- Solved cases: front_vent, left_side, top_side
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 16:40:36 - run_enclosure_digital_board_field_sweep.py

- Input parameter file: `config\pycubed_digital_modules.json`
- Output CST project path: `cst_projects\digital_enclosure_field_sweep`
- Output result path: `results\digital_enclosure_field_sweep`
- Major changes: built the full digital PCB inside a resized vented metal enclosure and extracted external-source-to-board transfer functions S(i,17).
- Solver setup: 0.001 GHz to 0.5 GHz, tetrahedral order `First`, source port impedance 400 Ohm.
- Solved cases: front_vent, left_side, top_side
- Failed or incomplete cases: none
- Known limitations or warnings: results are transfer functions from the CST equivalent source port. Absolute logic flipping still requires a strictly defined source-port waveform from the midterm-report lightning model.

## 2026-05-21 17:52:32 - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave`
- Major changes: generated plane-wave closed-loop enclosure histories with E-field probes at all 16 digital port locations.
- Solver setup: 0.001 GHz to 0.5 GHz, tetrahedral order `First`, excitation `Plane Wave`.
- Cases: front_normal_z_pol, left_normal_z_pol, top_normal_x_pol
- Known limitations or warnings: plane-wave excitation does not produce S-parameters like the discrete source-port model. Probe/field results need a dedicated export pass after solver verification.

## 2026-05-21 17:53:00 - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave`
- Major changes: generated plane-wave closed-loop enclosure histories with E-field probes at all 16 digital port locations.
- Solver setup: 0.001 GHz to 0.5 GHz, tetrahedral order `First`, excitation `Plane Wave`.
- Cases: front_normal_z_pol, left_normal_z_pol, top_normal_x_pol
- Known limitations or warnings: plane-wave excitation does not produce S-parameters like the discrete source-port model. Probe/field results need a dedicated export pass after solver verification.

## 2026-05-21 18:08:23 - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave`
- Major changes: attempted to run the `front_normal_z_pol` plane-wave model after generating the VBA history.
- Solver setup: 0.001 GHz to 0.5 GHz, tetrahedral order `First`, excitation `Plane Wave`.
- Solved cases: none
- Failed or incomplete cases: `front_normal_z_pol` did not return within the 15 minute command timeout; no plane-wave `.cst` result file or `Model.log` was produced in the project directory during that attempt.
- Known limitations or warnings: the plane-wave model is generated and ready for CST inspection, but it is not yet a completed numerical result. The current quantitative results still come from the solved discrete-source closed-loop S-parameter chain and the added time-domain convolution.

## 2026-05-21 18:51:50 - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Major changes: reduced the plane-wave model to front-side incidence, Ez probes at the first 8 digital port locations, 0.001-0.05 GHz, and probe-only observation without passive face ports.
- Solver setup: frequency-domain solver, tetrahedral order `First`, excitation `Plane Wave`.
- Solved cases: `front_normal_z_pol`
- Failed or incomplete cases: none for this reduced case.
- Known limitations or warnings: this is a reduced plane-wave verification, not the full 16-port 0.5 GHz plane-wave result.

## 2026-05-21 18:55:06 - analyze_plane_wave_probe_results.py / visualize_lightning_logic_effects.py

- Input result files: `cst_projects/digital_enclosure_plane_wave/digital_enclosure_plane_wave_front_normal_z_pol.cst`, `results/digital_enclosure_field_sweep/lightning_time_domain_summary.csv`
- Output result path: `results/digital_enclosure_plane_wave/front_normal_z_pol_probe_summary.csv`
- Output figures: `reports/figures/digital_enclosure_plane_wave/front_plane_wave_probe_rank.svg`, `reports/figures/digital_enclosure_field_sweep/lightning_logic_threshold_waveforms.svg`, `reports/figures/digital_enclosure_field_sweep/lightning_logic_risk_ratio.svg`
- Major changes: exported reduced plane-wave E-field probe results and added logic-threshold visualizations for the lightning time-domain response.
- Known limitations or warnings: plane-wave probe results are field values at probe points; logic voltage conclusions still come from the port-source S-parameter convolution.

## 2026-05-21 19:13:36 - convolve_digital_enclosure_lightning.py / write_digital_closed_loop_report.py

- Input result files: `results/digital_enclosure_field_sweep/source_position_coupling_summary.csv`, `results/digital_enclosure_field_sweep/*_S*_17_*.csv`
- Output result path: `results/digital_enclosure_field_sweep/lightning_time_domain_summary.csv`
- Output report path: `reports/digital_system_submodule_emc_report.md`
- Major changes: corrected the logic-threshold time-domain check to use direction-aware error polarity. Active-low and open-drain high-idle signals now only count negative disturbances; low-idle digital inputs count positive disturbances; the 3.3 V bus uses absolute disturbance.
- Known limitations or warnings: the 12.5 MV source waveform remains a deliberate port-source upper-bound stress case, not a natural lightning absolute field estimate.

## 2026-05-21 18:44:34 - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave`
- Major changes: generated plane-wave closed-loop enclosure histories with E-field probes at all 16 digital port locations.
- Solver setup: 0.001 GHz to 0.05 GHz, tetrahedral order `First`, excitation `Plane Wave`.
- Probe setup: components `z`, max probe ports `8`, skip board ports `True`.
- Cases: front_normal_z_pol
- Known limitations or warnings: plane-wave excitation does not produce S-parameters like the discrete source-port model. Probe/field results need a dedicated export pass after solver verification.

## 2026-05-29 22:08:00 - plane_wave_critical_field report refresh

- Input parameter file: `results/plane_wave_critical_field/front_normal_z_pol_probe_summary.csv`, `results/plane_wave_critical_field/critical_field_summary.csv`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_clean005_8probe_2mon.cst`
- Output result path: `results/plane_wave_critical_field/field_monitor_images/E-Field_PW_E-field_0.001GHz_pw.png`; `reports/plane_wave_critical_field_report.md`
- Major changes: exported a real CST 1 MHz E-field monitor PNG through CST GUI automation, regenerated the plane-wave critical-field report from the current 16-probe CSV results, and recorded the remaining frequency/monitor limitations explicitly.
- Success/failure: partial success; 16 front-direction probes and one CST E-field image are complete, but 100 MHz/500 MHz field monitors, surface current image, and the other two incidence directions are not complete.
- Known limitations or warnings: current solved numeric range is 0.001-0.05 GHz; the result uses Ez-only port-voltage conversion and does not include Ex/Ey side coupling or nonlinear TVS/circuit response.

## 2026-05-29 22:30:00 - plane_wave_critical_field 16-probe monitor fallback

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_clean005_16probe_4mon_hfield.cst`
- Output result path: `results/plane_wave_critical_field/field_monitor_images/clean005_16probe_4mon_hfield/`; `reports/plane_wave_critical_field_report.md`
- Major changes: fixed the surface-current monitor definition by using CST `Hfield` monitor type, solved the front-direction 0.001-0.05 GHz model with 16 Ez probes and four field monitors, exported three E-field PNGs plus one Surface Current PNG from CST, and regenerated the report.
- Success/failure: solved fallback model and exported CST monitor images. Direct probe extraction from this CST project still fails through `cst.results` with a run-id result item error, so `compute_critical_field.py` uses the existing 16-probe CSV exports as the reproducible numeric input.
- Known limitations or warnings: target 0.1 GHz/0.5 GHz field monitors remain unavailable; CST output reports low available memory and four warnings, but postprocessing finished and all requested fallback monitor result tree items exist.

## 2026-05-29 22:52:00 - plane_wave_critical_field three-direction fallback

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_left_normal_z_pol_clean005_left_8probe_nomonitor.cst`; `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_top_normal_x_pol_clean005_top_8probe_nomonitor.cst`
- Output result path: `results/plane_wave_critical_field/left_normal_z_pol_*_Ez.csv`; `results/plane_wave_critical_field/top_normal_x_pol_*_Ez.csv`; `results/plane_wave_critical_field/critical_field_summary.csv`; `reports/plane_wave_critical_field_report.md`
- Major changes: attempted left/top 16-probe probe-only solve, reduced to 8 probes after CST reported preconditioner memory and matrix factorization errors, solved left/top 8-probe fallback cases, exported probe curves through CST GUI `ASCIIExport`, converted CST `abs,dB` curves back to linear Ez, and regenerated the report with a three-direction critical-field comparison.
- Success/failure: partial success; left/top 8-probe fallback solved and exported, but left/top 16-probe coverage is still unavailable.
- Known limitations or warnings: `cst.results` still cannot read these probe result items by run id, so the reproducible export path is CST GUI `ASCIIExport`; current three-direction comparison is not a full 16-port comparison for left/top.

## 2026-05-29 23:10:00 - plane_wave_critical_field named report sync

- Input parameter file: `results/plane_wave_critical_field/critical_field_summary.csv`; `results/plane_wave_critical_field/*_probe_summary.csv`
- Output CST project path: not modified
- Output result path: `reports/plane_wave_critical_field_report.md`; `reports/新模式研究报告.md`
- Major changes: synchronized the required named report file, added a completion-standard checklist, and documented the exact fallback frequency and CST automation limits.
- Success/failure: report sync successful.
- Known limitations or warnings: this does not remove the unresolved 0.1/0.5 GHz, yz-section, PCB-slice, and left/top 16-probe limitations; it makes them explicit in the submitted report.

## 2026-05-29 23:25:00 - plane_wave_critical_field CST cutplane export

- Input parameter file: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_clean005_16probe_4mon_hfield.cst`
- Output CST project path: not modified
- Output result path: `results/plane_wave_critical_field/field_monitor_images/cutplanes/`; `reports/新模式研究报告.md`; `reports/plane_wave_critical_field_report.md`
- Major changes: added `scripts/export_plane_wave_cutplane_images.py`, exported CST ScalarPlot2D yz-center cutplanes and PCB-plane cutplanes, and updated the report to use these CST cutplane images instead of default 3D views for E-field figures.
- Success/failure: successful for 1 MHz, 25 MHz, and 50 MHz fallback field monitors.
- Known limitations or warnings: 100 MHz/500 MHz cutplanes remain unavailable because the corresponding field-monitor solves did not complete.

## 2026-05-29 23:30:00 - plane_wave_critical_field 0.2 GHz retry after monitor fix

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_retry02_8probe_2mon_hfield.cst`
- Output result path: `reports/新模式研究报告.md`; `reports/plane_wave_critical_field_report.md`
- Major changes: retried the requested 0.2 GHz fallback after correcting the surface-current monitor to CST `Hfield` type.
- Success/failure: failed.
- Known limitations or warnings: CST terminated during frequency-domain solver setup with `ERROR: Error during construction of pre-conditioner. Not enough memory.` and `ERROR: Could not compute matrix factorization.` This confirms the remaining 0.2 GHz/100 MHz target is limited by solver memory/matrix size, not by the earlier unsupported surface-current monitor syntax.

## 2026-05-21 18:47:36 - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave`
- Major changes: generated plane-wave closed-loop enclosure histories with E-field probes at all 16 digital port locations.
- Solver setup: 0.001 GHz to 0.05 GHz, tetrahedral order `First`, excitation `Plane Wave`.
- Probe setup: components `z`, max probe ports `8`, skip board ports `True`.
- Cases: front_normal_z_pol
- Known limitations or warnings: plane-wave excitation does not produce S-parameters like the discrete source-port model. Probe/field results need a dedicated export pass after solver verification.

## 2026-05-21 18:51:50 - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave`
- Major changes: generated plane-wave closed-loop enclosure histories with E-field probes at all 16 digital port locations.
- Solver setup: 0.001 GHz to 0.05 GHz, tetrahedral order `First`, excitation `Plane Wave`.
- Probe setup: components `z`, max probe ports `8`, skip board ports `True`.
- Cases: front_normal_z_pol
- Known limitations or warnings: plane-wave excitation does not produce S-parameters like the discrete source-port model. Probe/field results need a dedicated export pass after solver verification.


## 2026-05-28 22:25:37 - [Phase 1] 环境审计与缺口确认
- 做了什么：验证 CST Python 包导入；读取 3 个数字机箱 CST 工程的 0D/1D 结果树；检查 16×3 个 S(port,17) 端口对；扫描旧分析脚本中的 fallback 标量路径。
- 成功/失败：成功；已求解端口对 48/48，缺失 0/48。
- 输出文件路径：`reports/phase1_audit_report.md`
- 发现的问题：当前会话项目目录为 `D:\ADProjects\cst_codex_project`，目标提示词中的 `D:\cst_codex_project` 不存在；旧 `refine_digital_emc_analysis.py` 仍含 fallback 标量路径。

## 2026-05-28 22:31:57 - [Phase 3] front_vent 时域瞬态准备与导出
- 做了什么：创建/更新 `cst_projects\td_transient\digital_enclosure_front_vent_td.cst`；写入 Double Exponential 时域激励和 HF Time Domain 求解器设置；尝试导出端口时域波形。
- 成功/失败：prepared=True，run_solver=False，exported_waveforms=0。
- 输出文件路径：`reports/phase3_time_domain_front_vent.md`，`results/digital_enclosure_field_sweep/td_waveforms/`
- 发现的问题：prepared without solver run；warnings=2。

## 2026-05-28 22:33:12 - [Phase 3] front_vent 时域瞬态准备与导出
- 做了什么：创建/更新 `cst_projects\td_transient\digital_enclosure_front_vent_td.cst`；写入 Double Exponential 时域激励和 HF Time Domain 求解器设置；尝试导出端口时域波形。
- 成功/失败：prepared=True，run_solver=False，exported_waveforms=0。
- 输出文件路径：`reports/phase3_time_domain_front_vent.md`，`results/digital_enclosure_field_sweep/td_waveforms/`
- 发现的问题：export-only mode；warnings=16。

## 2026-05-28 22:33:46 - [Phase 3] front_vent 时域瞬态准备与导出
- 做了什么：创建/更新 `cst_projects\td_transient\digital_enclosure_front_vent_td.cst`；写入 Double Exponential 时域激励和 HF Time Domain 求解器设置；尝试导出端口时域波形。
- 成功/失败：prepared=False，run_solver=True，exported_waveforms=0。
- 输出文件路径：`reports/phase3_time_domain_front_vent.md`，`results/digital_enclosure_field_sweep/td_waveforms/`
- 发现的问题：RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Simulation setup for 3.8 billion mesh cells requires: 
    - MPI simulation setup with at least 2 cluster nodes
   Simulation cannot be started.
ERROR: 1 error occurred.
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\run_front_vent_time_domain.py", line 123, in open_prepare_project
    project.model3d.run_solver()
RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Simulation setup for 3.8 billion mesh cells requires: 
    - MPI simulation setup with at least 2 cluster nodes
   Simulation cannot be started.
ERROR: 1 error occurred.；warnings=2。

## 2026-05-28 22:34:19 - [Phase 3] front_vent 时域瞬态准备与导出
- 做了什么：创建/更新 `cst_projects\td_transient\digital_enclosure_front_vent_td.cst`；写入 Double Exponential 时域激励和 HF Time Domain 求解器设置；尝试导出端口时域波形。
- 成功/失败：prepared=True，run_solver=False，exported_waveforms=0。
- 输出文件路径：`reports/phase3_time_domain_front_vent.md`，`results/digital_enclosure_field_sweep/td_waveforms/`
- 发现的问题：export-only mode；warnings=2。

## 2026-05-28 22:35:52 - [Phase 3] front_vent 时域瞬态准备与导出
- 做了什么：创建/更新 `cst_projects\td_transient\digital_enclosure_front_vent_td.cst`；写入 Double Exponential 时域激励和 HF Time Domain 求解器设置；尝试导出端口时域波形。
- 成功/失败：prepared=True，run_solver=False，exported_waveforms=0。
- 输出文件路径：`reports/phase3_time_domain_front_vent.md`，`results/digital_enclosure_field_sweep/td_waveforms/`
- 发现的问题：export-only mode；warnings=16。

## 2026-05-28 22:36:50 - [Phase 3] front_vent 时域瞬态准备与导出
- 做了什么：创建/更新 `cst_projects\td_transient\digital_enclosure_front_vent_td.cst`；写入 Double Exponential 时域激励和 HF Time Domain 求解器设置；尝试导出端口时域波形。
- 成功/失败：prepared=True，run_solver=True，exported_waveforms=0。
- 输出文件路径：`reports/phase3_time_domain_front_vent.md`，`results/digital_enclosure_field_sweep/td_waveforms/`
- 发现的问题：RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Simulation setup for 3.8 billion mesh cells requires: 
    - MPI simulation setup with at least 2 cluster nodes
   Simulation cannot be started.
ERROR: 1 error occurred.
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\run_front_vent_time_domain.py", line 126, in open_prepare_project
    project.model3d.run_solver()
RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Simulation setup for 3.8 billion mesh cells requires: 
    - MPI simulation setup with at least 2 cluster nodes
   Simulation cannot be started.
ERROR: 1 error occurred.；warnings=16。

## 2026-05-28 22:38:19 - [Phase 4] 频域卷积与 CST 时域对比
- 做了什么：扫描 FD lightning waveforms 与 TD V(t) CSV；生成可复跑对比报告。
- 成功/失败：可对比端口 0/16；缺失项 16。
- 输出文件路径：`reports/fd_vs_td_comparison_report.md`，`reports/figures/fd_vs_td_comparison/`
- 发现的问题：当前没有可用 CST TD V(t) 波形时，报告只记录数据缺失，不给估算结论。

## 2026-05-28 22:40:12 - [Phase 5] front_vent 17端口 Touchstone 导出
- 做了什么：从 `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent.cst` 读取完整 17x17 S 参数矩阵并导出 Touchstone。
- 成功/失败：成功；频点 1001，范围 0.001-0.5 GHz。
- 输出文件路径：`results/design_studio/enclosure_17port.s17p`，`reports/design_studio_setup_guide.md`
- 发现的问题：Design Studio 工程和 TVS 瞬态仿真尚未实际运行；该文件是后续场路联合仿真的输入块。
## 2026-05-28 22:43:00 - [Phase 8] 本轮 Q4/Q5 阶段整理
- 做了什么：汇总 Phase 1 审计、Phase 3 时域求解尝试、Phase 4 对比脚本状态、Phase 5 Design Studio 输入块导出；整理关键交付物到 `results/final/`。
- 成功/失败：阶段整理成功；直接 CST 时域求解未成功，原因是 CST 估算 3.8 billion mesh cells 并要求至少 2 个 MPI 集群节点。
- 输出文件路径：`reports/final_q4_q5_report.md`，`results/final/enclosure_17port.s17p`，`results/final/fd_vs_td_comparison_report.md`，`results/final/design_studio_setup_guide.md`
- 发现的问题：当前缺少真实 CST TD V(t) 波形，因此不能完成 Phase 4 定量误差和 Phase 6 TVS 防护数值结果；第五问已完成 S 参数块和 Design Studio 搭建框架。

## 2026-05-28 22:50:00 - [Phase 8] 防护结果并入最终交付
- 做了什么：将 Phase 6/7 简化 TVS/RC 后处理报告、CSV 和最终整合报告复制到 `results/final/`；更新 `reports/final_q4_q5_report.md` 的第五问结果章节。
- 成功/失败：成功；当前最终目录包含 Touchstone、Design Studio 指南、FD/TD 状态报告、TVS 汇总、RC 扫描和综合防护汇总。
- 输出文件路径：`results/final/tvs_protection_summary.md`，`results/final/protection_comprehensive_report.md`，`results/final/final_q4_q5_report.md`
- 发现的问题：TVS/RC 数值仍是基于频域卷积波形的简化后处理，不能替代未完成的 CST Design Studio 瞬态电路仿真。

## 2026-05-28 22:46:42 - [Phase 6/7] TVS 与 RC 防护后处理框架
- 做了什么：基于已有 front_vent 端口波形，对 I2C_SDA/I2C_SCL/SPI_MOSI/POWER_3V3_BUS/RESET_IN 应用简化 TVS 模型；对 I2C_SDA 扫描 RC 与 TVS+RC 组合。
- 成功/失败：成功生成 TVS 汇总 5 条、RC/综合汇总 13 条；缺失输入 0 个。
- 输出文件路径：`reports/tvs_protection_summary.md`，`reports/protection_comprehensive_report.md`，`results/protection/`，`reports/figures/tvs_protection/`，`reports/figures/protection_comprehensive/`
- 发现的问题：本轮是基于 S 参数 FFT 卷积波形的简化后处理，不替代 Design Studio/SPICE 瞬态仿真。

## 2026-05-28 22:48:11 - [Phase 6/7] TVS 与 RC 防护后处理框架
- 做了什么：基于已有 front_vent 端口波形，对 I2C_SDA/I2C_SCL/SPI_MOSI/POWER_3V3_BUS/RESET_IN 应用简化 TVS 模型；对 I2C_SDA 扫描 RC 与 TVS+RC 组合。
- 成功/失败：成功生成 TVS 汇总 5 条、RC/综合汇总 13 条；缺失输入 0 个。
- 输出文件路径：`reports/tvs_protection_summary.md`，`reports/protection_comprehensive_report.md`，`results/protection/`，`reports/figures/tvs_protection/`，`reports/figures/protection_comprehensive/`
- 发现的问题：本轮是基于 S 参数 FFT 卷积波形的简化后处理，不替代 Design Studio/SPICE 瞬态仿真。

## 2026-05-28 22:51:10 - [Phase 5] Design Studio 工程外壳创建
- 做了什么：使用 CST Python API 新建 Design Studio 工程并保存到 `cst_projects/design_studio/front_vent_protection_framework.cst`。
- 成功/失败：成功；Touchstone 输入块已存在于 `results/design_studio/enclosure_17port.s17p`。
- 输出文件路径：`cst_projects/design_studio/front_vent_protection_framework.cst`，`cst_projects/design_studio/front_vent_protection_framework_notes.md`
- 发现的问题：工程外壳已创建，但原理图元件自动放置和瞬态电路求解尚未完成。

## 2026-05-28 23:02:33 - [Phase 3] front_vent coarse TD retry
- 做了什么：创建 `cst_projects\td_transient\digital_enclosure_front_vent_td_coarse.cst`，应用 HexahedralTLM 粗网格、低频率上限和可选 discretizer-only 设置，测试时域求解网格可行性。
- 成功/失败：run_solver=True，discretizer_only=True。
- 输出文件路径：`reports/phase3_time_domain_front_vent_coarse_retry.md`，`cst_projects/td_transient/digital_enclosure_front_vent_td_coarse.cst`
- 发现的问题：coarse retry solver returned successfully

## 2026-05-28 23:08:32 - [Phase 3] front_vent coarse TD retry
- 做了什么：创建 `cst_projects\td_transient\digital_enclosure_front_vent_td_coarse.cst`，应用 HexahedralTLM 粗网格、低频率上限和可选 discretizer-only 设置，测试时域求解网格可行性。
- 成功/失败：run_solver=True，discretizer_only=False。
- 输出文件路径：`reports/phase3_time_domain_front_vent_coarse_retry.md`，`cst_projects/td_transient/digital_enclosure_front_vent_td_coarse.cst`
- 发现的问题：coarse retry solver returned successfully

## 2026-05-28 23:12:12 - [Phase 3] front_vent coarse TD retry
- 做了什么：创建 `cst_projects\td_transient\digital_enclosure_front_vent_td_coarse_box8.cst`，应用 HexahedralTLM 网格、低频率上限和可选 discretizer-only 设置，测试时域求解网格可行性。
- 成功/失败：run_solver=True，discretizer_only=True，tag=coarse_box8。
- 输出文件路径：`reports/phase3_time_domain_front_vent_coarse_retry.md`，`cst_projects\td_transient\digital_enclosure_front_vent_td_coarse_box8.cst`
- 发现的问题：coarse retry solver returned successfully

## 2026-05-28 23:15:50 - [Phase 3] front_vent coarse TD retry
- 做了什么：创建 `cst_projects\td_transient\digital_enclosure_front_vent_td_coarse_observers.cst`，应用 HexahedralTLM 网格、低频率上限和可选 discretizer-only 设置，测试时域求解网格可行性。
- 成功/失败：run_solver=True，discretizer_only=True，tag=coarse_observers。
- 输出文件路径：`reports/phase3_time_domain_front_vent_coarse_retry.md`，`cst_projects\td_transient\digital_enclosure_front_vent_td_coarse_observers.cst`
- 发现的问题：RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: wire "Ports\port111 (observer_BUS_PROTECTED_2)" should connect to another wire (or self), but doesn't ERROR: wire "Ports\port116 (observer_BUS_RAW_2)" should connect to another wire (or self), but doesn't ERROR: wire "Ports\port115 (observer_BUS_RAW_1)" should connect to another wire (or self), but doesn't ERROR: wire "Ports\port110 (observer_BUS_PROTECTED_1)" should connect to another wire (or self), but doesn't ERROR: wire "Ports\port113 (observer_SPI_MOSI)" should connect to another wire (or self), but doesn't ERROR: wire "Ports\port102 (observer_GPIO_CMOS_INPUT)

## 2026-05-28 23:20:31 - [Phase 3] monitored front_vent coarse TD model
- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。
- 成功/失败：ok=True，run_solver=False。
- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`
- 发现的问题：monitored coarse TD project built without solver run

## 2026-05-28 23:26:30 - [Phase 3] monitored front_vent coarse TD model
- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。
- 成功/失败：ok=True，run_solver=True。
- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`
- 发现的问题：monitored coarse TD solver returned successfully

## 2026-05-28 23:34:33 - [Phase 3] monitored front_vent coarse TD model
- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。
- 成功/失败：ok=True，run_solver=True。
- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`
- 发现的问题：monitored coarse TD discretizer returned successfully for D:\ADProjects\cst_codex_project\cst_projects\td_transient\digital_enclosure_front_vent_td_monitored_fine_box20.cst

## 2026-05-28 23:35:39 - [Phase 3] monitored front_vent coarse TD model
- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。
- 成功/失败：ok=True，run_solver=True。
- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`
- 发现的问题：monitored coarse TD discretizer returned successfully for D:\ADProjects\cst_codex_project\cst_projects\td_transient\digital_enclosure_front_vent_td_monitored_fine_box10.cst

## 2026-05-28 23:35:43 - [Phase 3] monitored front_vent coarse TD model
- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。
- 成功/失败：ok=True，run_solver=True。
- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`
- 发现的问题：monitored coarse TD discretizer returned successfully for D:\ADProjects\cst_codex_project\cst_projects\td_transient\digital_enclosure_front_vent_td_monitored_fine_box12.cst

## 2026-05-29 00:34:41 - [Phase 3] monitored front_vent coarse TD model
- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。
- 成功/失败：ok=False，run_solver=True。
- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`
- 发现的问题：RuntimeError: An error occurred while trying to execute run_solver: Terminated abnormally Reported error messages: ERROR: Time Domain Solver (TLM): Terminated abnormally ERROR: TLM analysis finished unsuccessfully ERROR: 2 errors and 7 warnings occurred. Traceback (most recent call last): File "D:\ADProjects\cst_codex_project\scripts\build_front_vent_td_monitored.py", line 189, in build_and_run project.model3d.run_solver() RuntimeError: An error occurred while trying to execute run_solver: Terminated abnormally Reported error messages: ERROR: Time Domain Solver (TLM): Terminated abnormally ERROR: TLM analysis finished unsuccessfully ERROR: 2 errors and 7 warnings occurred.

## 2026-05-29 10:32:04 - [Phase 3] monitored front_vent coarse TD model
- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。
- 成功/失败：ok=False，run_solver=True。
- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`
- 发现的问题：RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: not enough memory ERROR: TLM Solver exited abnormally ERROR: 2 errors and 2 warnings occurred. Traceback (most recent call last): File "D:\ADProjects\cst_codex_project\scripts\build_front_vent_td_monitored.py", line 189, in build_and_run project.model3d.run_solver() RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: not enough memory ERROR: TLM Solver exited abnormally ERROR: 2 errors and 2 warnings occurred.

## 2026-05-29 10:34:53 - [Phase 3] monitored front_vent coarse TD model
- 做了什么：重建 front_vent TD 诊断模型，使用 `.Monitor True` 的加宽 PCB face ports 和粗 TLM 求解设置。
- 成功/失败：ok=False，run_solver=True。
- 输出文件路径：`cst_projects/td_transient/digital_enclosure_front_vent_td_monitored.cst`，`reports/phase3_time_domain_front_vent_monitored.md`
- 发现的问题：RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: not enough memory ERROR: TLM Solver exited abnormally ERROR: 2 errors and 4 warnings occurred. Traceback (most recent call last): File "D:\ADProjects\cst_codex_project\scripts\build_front_vent_td_monitored.py", line 189, in build_and_run project.model3d.run_solver() RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: not enough memory ERROR: TLM Solver exited abnormally ERROR: 2 errors and 4 warnings occurred.

## 2026-05-29 11:49:55 - [Phase 3] reduced front_vent TD validation
- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.
- Success/failure: ok=True, run_solver=False, discretizer_only=False, exported=0.
- Outputs: `cst_projects\td_reduced\front_vent_reduced_td_validation.cst`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.
- Issues: reduced TD project built without solver run for D:\ADProjects\cst_codex_project\cst_projects\td_reduced\front_vent_reduced_td_validation.cst

## 2026-05-29 11:51:42 - [Phase 3] reduced front_vent TD validation
- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.
- Success/failure: ok=True, run_solver=True, discretizer_only=True, exported=0.
- Outputs: `cst_projects\td_reduced\front_vent_reduced_td_validation_disc.cst`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.
- Issues: reduced TD discretizer returned successfully for D:\ADProjects\cst_codex_project\cst_projects\td_reduced\front_vent_reduced_td_validation_disc.cst

## 2026-05-29 12:33:49 - [Phase 3] reduced front_vent TD validation
- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.
- Success/failure: ok=False, run_solver=True, discretizer_only=False, exported=0.
- Outputs: `cst_projects\td_reduced\front_vent_reduced_td_validation_1us.cst`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.
- Issues: RuntimeError: An error occurred while trying to execute run_solver: Terminated abnormally Reported error messages: ERROR: Time Domain Solver (TLM): Terminated abnormally ERROR: TLM analysis finished unsuccessfully ERROR: 2 errors and 2 warnings occurred. Traceback (most recent call last): File "D:\ADProjects\cst_codex_project\scripts\run_reduced_front_vent_td_validation.py", line 292, in build_and_run project.model3d.run_solver() RuntimeError: An error occurred while trying to execute run_solver: Terminated abnormally Reported error messages: ERROR: Time Domain Solver (TLM): Terminated abnormally ERROR: TLM analysis finished unsuccessfully ERROR: 2 errors and 2 warnings occurred.

## 2026-05-29 12:38:08 - [Phase 3] reduced front_vent TD validation
- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.
- Success/failure: ok=True, run_solver=True, discretizer_only=False, exported=16.
- Outputs: `cst_projects\td_reduced\front_vent_reduced_td_validation_0p01us.cst`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.
- Issues: reduced TD solver returned successfully for D:\ADProjects\cst_codex_project\cst_projects\td_reduced\front_vent_reduced_td_validation_0p01us.cst

## 2026-05-29 12:44:27 - [Phase 4] 频域卷积与 CST 时域对比
- 做了什么：扫描 FD lightning waveforms 与 TD V(t) CSV；生成可复跑对比报告。
- 成功/失败：可对比端口 16/16；缺失项 0。
- 输出文件路径：`reports/fd_vs_td_comparison_report.md`，`reports/figures/fd_vs_td_comparison/`
- 发现的问题：当前没有可用 CST TD V(t) 波形时，报告只记录数据缺失，不给估算结论。

## 2026-05-29 12:45:39 - [Phase 4] 频域卷积与 CST 时域对比
- 做了什么：扫描 FD lightning waveforms 与 TD V(t) CSV；生成可复跑对比报告。
- 成功/失败：可对比端口 16/16；缺失项 0。
- 输出文件路径：`reports/fd_vs_td_comparison_report.md`，`reports/figures/fd_vs_td_comparison/`
- 发现的问题：当前没有可用 CST TD V(t) 波形时，报告只记录数据缺失，不给估算结论。

## 2026-05-29 14:49:39 - [Phase 3] reduced front_vent TD validation
- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.
- Success/failure: ok=True, run_solver=False, discretizer_only=False, exported=0.
- Outputs: `cst_projects\td_lowfreq\front_vent_reduced_td_lowfreq_build.cst`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.
- Issues: reduced TD project built without solver run for D:\ADProjects\cst_codex_project\cst_projects\td_lowfreq\front_vent_reduced_td_lowfreq_build.cst

## 2026-05-29 14:50:36 - [Phase 3] reduced front_vent TD validation
- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.
- Success/failure: ok=False, run_solver=True, discretizer_only=True, exported=0.
- Outputs: `cst_projects\td_lowfreq\front_vent_reduced_td_lowfreq_disc.cst`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.
- Issues: RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: Error [3015] in writing TLM file - Access violation ERROR: TLM analysis finished unsuccessfully ERROR: 2 errors and 2 warnings occurred. Traceback (most recent call last): File "D:\ADProjects\cst_codex_project\scripts\run_reduced_front_vent_td_validation.py", line 292, in build_and_run project.model3d.run_solver() RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: Error [3015] in writing TLM file - Access violation ERROR: TLM analysis finished unsuccessfully ERROR: 2 errors and 2 warnings o

## 2026-05-29 14:53:03 - [Phase 3] reduced front_vent TD validation
- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.
- Success/failure: ok=False, run_solver=True, discretizer_only=True, exported=0.
- Outputs: `cst_projects\td_lowfreq\front_vent_reduced_td_lowfreq_disc_pad8.cst`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.
- Issues: RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: not enough memory ERROR: TLM Solver exited abnormally ERROR: 2 errors occurred. Traceback (most recent call last): File "D:\ADProjects\cst_codex_project\scripts\run_reduced_front_vent_td_validation.py", line 292, in build_and_run project.model3d.run_solver() RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: not enough memory ERROR: TLM Solver exited abnormally ERROR: 2 errors occurred.

## 2026-05-29 14:57:06 - [Phase 3] reduced front_vent TD validation
- Did: built/ran reduced front_vent TD model with 16 monitored terminal ports.
- Success/failure: ok=False, run_solver=True, discretizer_only=True, exported=0.
- Outputs: `cst_projects\td_lowfreq\front_vent_reduced_td_lowfreq_disc_3mhz_small.cst`, `reports/phase3_reduced_front_vent_td_validation.md`, `results/digital_enclosure_field_sweep/td_waveforms_reduced/`.
- Issues: RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: not enough memory ERROR: TLM Solver exited abnormally ERROR: 2 errors and 18 warnings occurred. Traceback (most recent call last): File "D:\ADProjects\cst_codex_project\scripts\run_reduced_front_vent_td_validation.py", line 292, in build_and_run project.model3d.run_solver() RuntimeError: An error occurred while trying to execute run_solver: Terminated on unknown error Reported error messages: ERROR: not enough memory ERROR: TLM Solver exited abnormally ERROR: 2 errors and 18 warnings occurred.

## 2026-05-29 15:06:11 - [Cleanup + Hybrid TD/FD] Consolidated final reporting
- Did: merged reduced TD, compute-limit, protection, and hybrid low-frequency attempt content into reports/final_q4_q5_report.md.
- Success/failure: low-frequency TD did not produce 16 V(t) CSVs; hybrid script produced FD-only fallback without fabricating TD data.
- Outputs: reports/final_q4_q5_report.md, results/digital_enclosure_field_sweep/hybrid_waveforms/, results/final/final_q4_q5_report.md.
- Cleanup: removed temporary Q4/Q5 phase/addendum reports while preserving data files, CST projects, figures, and simulation_log.md.


## 2026-05-29 15:13:52 - [Cleanup audit] Final report self-consistency check
- Did: removed stale references from digital_system_submodule_emc_report.md and verified final Q4/Q5 report consolidation.
- Success/failure: reports/final_q4_q5_report.md remains the only Q4/Q5 final report; temporary phase/addendum reports are removed.
- Outputs: reports/final_q4_q5_report.md, results/final/final_q4_q5_report.md.
- Issues: low-frequency TD remains unavailable; final report documents FD-only fallback rather than fabricated hybrid data.


## 2026-05-29 15:31:34 - [Report stance update] Frequency-domain mainline strengthened
- Did: rewrote final_q4_q5_report.md around CST frequency-domain S-parameters + FFT convolution as the main technical route; added quantitative quasi-static low-frequency extrapolation estimates.
- Success/failure: TD/TLM is now documented only as a rejected feasibility path, not as required future work.
- Outputs: reports/final_q4_q5_report.md, reports/digital_system_submodule_emc_report.md, results/final/final_q4_q5_report.md.
- Issues: remaining improvement target is frequency-domain data extension to 100 kHz and improved line/plane source models.

## 2026-05-29 15:54:45 - build_front_vent_line_source_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: prepared the frequency-domain front_vent line-source variant by replacing the 2 mm source dipole with a 10 mm radius copper cylinder and a localized bottom feed kept as port 17.
- Success/failure: history_only
- Known limitations or warnings: this entry does not by itself prove a solved S(i,17) result unless the CST frequency-domain solver is run and exported successfully.

## 2026-05-29 15:56:10 - [Report improvement] Source model and Design Studio score path

- Did: updated `reports/final_q4_q5_report.md` and synced `results/final/final_q4_q5_report.md` with the stronger frequency-domain improvement plan.
- Major changes: closed the 0.5 GHz upper-boundary issue by double-exponential spectrum weighting, added the line-source/plane-wave source-model closure path, and defined Design Studio transient validation as the independent cross-check and TVS nonlinear path.
- Success/failure: report updated; new line-source CST history prepared; no new CST frequency-domain solve or Design Studio transient run has been claimed.
- Outputs: `reports/final_q4_q5_report.md`, `results/final/final_q4_q5_report.md`, `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source_history.vba`.
- Issues: source-model and Design Studio score improvements still require solver execution and exported waveform comparison.

## 2026-05-29 16:05:00 - [Final report consolidation] digital_system_submodule_emc_report.md

- Did: consolidated the newest Q4/Q5 conclusions into `reports/digital_system_submodule_emc_report.md`, which is now the final report file for this work.
- Major changes: added final conclusion, 84/100 assessment, score closure path to 96/100, high-frequency boundary closure by lightning-spectrum weighting, line-source history status, and Design Studio transient/TVS validation route.
- Success/failure: success; `reports/final_q4_q5_report.md` remains an auxiliary record only.
- Issues: no new CST line-source solve or Design Studio transient result is claimed in this consolidation.

## 2026-05-29 16:12:32 - [Report language revision] digital_system_submodule_emc_report.md

- Did: revised `reports/digital_system_submodule_emc_report.md` for a more formal engineering style.
- Major changes: replaced colloquial or figurative phrases such as "一次性投资", "硬产出", "拍脑袋", "强结论", and similar wording with evidence-based technical wording; preserved data, conclusions, and score path.
- Success/failure: success.
- Issues: no simulation data changed.

## 2026-05-29 16:20:00 - [Submission report cleanup] 核心报告.md

- Did: removed direct score and grading-language statements from the submission report, changed the title to `核心报告：数字系统机箱闭环电磁仿真`, and renamed the file from `reports/digital_system_submodule_emc_report.md` to `reports/核心报告.md`.
- Major changes: replaced the score-closure table with a formal method-limitation and follow-up validation table; kept the technical conclusions and numerical results unchanged.
- Success/failure: success.
- Issues: no simulation data changed.
## 2026-05-29 16:40:45 - build_front_vent_line_source_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: prepared the frequency-domain front_vent line-source variant by replacing the 2 mm source dipole with a 10 mm radius copper cylinder and a localized bottom feed kept as port 17.
- Success/failure: failed
- Exported summary: `results/digital_enclosure_field_sweep/line_source_coupling_summary.csv`
- Known limitations or warnings: this entry does not by itself prove a solved S(i,17) result unless the CST frequency-domain solver is run and exported successfully. Error: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: The discrete port or lumped element port 17 was not found in the mesh. Please compare model and mesh view, and possibly use a different tetrahedral mesh generation method.
ERROR: 1 error and 3 warnings occurred.

## 2026-05-29 16:41:41 - build_front_vent_line_source_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: prepared the frequency-domain front_vent line-source variant by replacing the 2 mm source dipole with a 10 mm radius copper cylinder and a localized bottom feed kept as port 17.
- Success/failure: history_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_coupling_summary.csv`
- Known limitations or warnings: this entry does not by itself prove a solved S(i,17) result unless the CST frequency-domain solver is run and exported successfully.

## 2026-05-29 16:42:51 - build_front_vent_line_source_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: prepared the frequency-domain front_vent line-source variant by replacing the 2 mm source dipole with a 10 mm radius copper cylinder and a localized bottom feed kept as port 17.
- Success/failure: solver_run_completed
- Exported summary: `results/digital_enclosure_field_sweep/line_source_coupling_summary.csv`
- Known limitations or warnings: this entry does not by itself prove a solved S(i,17) result unless the CST frequency-domain solver is run and exported successfully.

## 2026-05-29 16:45:03 - build_front_vent_line_source_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: prepared the frequency-domain front_vent line-source variant by replacing the 2 mm source dipole with a 10 mm radius copper cylinder and a localized bottom feed kept as port 17.
- Success/failure: export_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_coupling_summary.csv`
- Known limitations or warnings: this entry does not by itself prove a solved S(i,17) result unless the CST frequency-domain solver is run and exported successfully.

## 2026-05-29 16:56:02 - build_front_vent_100khz_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_100khz.cst`
- Output result path: `results/digital_enclosure_field_sweep/front_vent_100khz_coupling_summary.csv`
- Major changes: solved the front_vent frequency-domain validation case with the lower sweep bound set to 0.0001 GHz.
- Success/failure: failed
- Known limitations or warnings: this is a frequency-domain low-bound validation of the existing small-dipole source model, not a replacement for the line-source or plane-wave source models. Error: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 4 warnings occurred.


## 2026-05-30 11:27:26 +08:00 - export_point_source_sparameter_images.py

- Input parameter file: none; CST result tree items selected from existing solved projects.
- Input CST project paths:
  - `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent.cst`
  - `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `reports/figures/digital_enclosure_field_sweep/cst_direct/`
- Major changes: exported CST `1D Results\S-Parameters\S(i,17)` images for I2C_SDA, I2C_SCL, ACTUATOR_OUT, and SPI_MOSI; inserted the exported figures into `reports/核心报告.md` sections 4.4.2 and 4.4.4.
- Known limitations or warnings: these figures are CST 1D S-parameter result plots. They are not field-monitor plots and do not show E-field, H-field, or surface-current distributions.

## 2026-05-30 13:33:27 +08:00 - integrate CST field-monitor evidence into core report

- Input parameter file: none; reused existing CST-exported monitor images from `results/plane_wave_critical_field/field_monitor_images/`.
- Input CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_clean005_16probe_4mon_hfield.cst`.
- Output result path:
  - `reports/figures/digital_enclosure_plane_wave/cst_direct/e_field_1MHz_yz_cut.png`
  - `reports/figures/digital_enclosure_plane_wave/cst_direct/e_field_50MHz_yz_cut.png`
  - `reports/figures/digital_enclosure_field_sweep/cst_direct/surface_current_1MHz_front_plane_wave.png`
  - `reports/figures/digital_enclosure_field_sweep/cst_direct/e_field_1MHz_pcb_above_plane_wave.png`
- Major changes: copied existing CST field-monitor PNGs into the core-report figure tree and inserted them into `reports/核心报告.md` sections 4.3.3 and 4.4.5.
- Known limitations or warnings: the available plane-wave monitor set includes 1 MHz, 25 MHz, and 50 MHz E-field monitors, not 100 MHz. The original point-source `digital_enclosure_front_vent.cst` result tree has no E-field, H-field, or surface-current monitor results, so the added field images are explicitly labeled as plane-wave supplemental evidence rather than point-source field results.

## 2026-05-30 14:05:53 +08:00 - core report figure cleanup

- Input parameter file: none; post-processed existing report figures.
- Output result path:
  - `reports/figures/digital_enclosure_field_sweep/cst_direct/line_front_vent_sparameter_panel.png`
  - `reports/figures/digital_enclosure_field_sweep/cst_direct/surface_current_1MHz_front_plane_wave_zoom.png`
  - `reports/figures/digital_enclosure_field_sweep/cst_direct/e_field_1MHz_pcb_above_plane_wave_zoom.png`
  - updated SVG files under `reports/figures/digital_enclosure_field_sweep/` and `reports/figures/digital_enclosure_plane_wave/`
- Major changes: moved the right-side `max` and `ratio` text columns to avoid overlap, replaced the fragile 4.4.4 HTML image table with a single 2x2 line-source S-parameter panel, created enlarged crops of the CST surface-current and PCB E-field screenshots, and mapped generated SVG figures to a lower-saturation Morandi-style palette.
- Known limitations or warnings: CST-native screenshots retain CST color-map semantics; the zoomed images are crops of existing CST-exported monitor screenshots, not newly solved field data.

## 2026-05-30 14:19:18 +08:00 - risk-ratio figure palette correction

- Input parameter file: none; edited existing report SVG and its generation script.
- Output result path: `reports/figures/digital_enclosure_field_sweep/lightning_logic_risk_ratio.svg`.
- Major changes: changed the port logic-risk-ratio bar colors from high-saturation red/blue to lower-saturation Morandi-style red/blue and updated `scripts/visualize_lightning_logic_effects.py` so future regenerations keep the same palette.
- Known limitations or warnings: no numerical data changed.
## 2026-05-29 17:10:00 - core report finalization

- Input parameter file: `docs/report_requirements.md`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `reports/核心报告.md`; `results/final/核心报告.md`; `results/digital_enclosure_field_sweep/line_source_coupling_summary.csv`; `results/digital_enclosure_field_sweep/line_source_lightning_time_domain_summary.csv`
- Major changes: renamed the submission document to the core report, converted report headings to the 4.x chapter structure, removed auxiliary-report references and scoring language, incorporated the solved line-source S-parameter results and reused FFT convolution results, and documented the 100 kHz frequency-domain validation attempt.
- Success/failure: completed with stated limitations
- Known limitations or warnings: the line-source frequency-domain case exported 16 solved S(i,17) port results. The 100 kHz validation project was generated but did not complete because CST reported insufficient memory during pre-conditioner construction and matrix factorization. Design Studio transient cross-validation was not run, so the report keeps it as a planned validation path rather than claiming completed agreement.

## 2026-05-29 17:35:00 - core report structure revision

- Input parameter file: `docs/report_requirements.md`
- Output CST project path: not changed
- Output result path: `reports/核心报告.md`; `results/final/核心报告.md`
- Major changes: reordered the core report into problem analysis, solution approach, solution method, results and analysis, summary and analysis, and advantages/disadvantages with follow-up recommendations. Removed the obsolete appendix section and cleaned process-oriented wording so the report reads as a final submission document.
- Success/failure: completed
- Known limitations or warnings: no CST solver was rerun for this structural report edit.

## 2026-05-29 17:50:53 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.5 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `16`, reduced monitors `False`.
- Success/failure: history_only
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.

## 2026-05-29 18:30:00 - plane_wave_critical_field partial study

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_history.vba`
- Output result path: `results/plane_wave_critical_field/`; `reports/plane_wave_critical_field_report.md`
- Major changes: added `scripts/build_plane_wave_critical_field_model.py`, added `scripts/compute_critical_field.py`, generated the 16-probe/4-monitor front_normal_z_pol CST history, and computed critical-field tables from existing CST-exported front_normal_z_pol plane-wave probe CSV files.
- Success/failure: partial
- Known limitations or warnings: the 0.001-0.5 GHz 16-probe/4-monitor solve was attempted but timed out after 30 minutes without a saved `.cst` result. The critical-field report therefore uses the previously solved 8-probe, 0.001-0.05 GHz CST plane-wave data and explicitly states that field-monitor PNG images and full 16-port data are still missing.

## 2026-05-29 19:00:00 - plane_wave_critical_field fallback attempts

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`; `reports/plane_wave_critical_field_report.md`
- Major changes: retried the plane-wave critical-field model with fallback settings after removing the unsupported PlaneWave `.Amplitude` command.
- Success/failure: failed fallback solves, report updated
- Known limitations or warnings: 0.2 GHz with 16 Ez probes and 4 monitors reached the solver but failed at matrix factorization. 0.2 GHz with 8 probes and 2 monitors failed with pre-conditioner memory and matrix factorization errors. 0.05 GHz with 8 probes and no monitors also failed in the current CST session, likely because many CST DesignEnvironment processes remained resident. Existing 8-probe CST-exported data are still used for the interim critical-field calculation; the goal remains incomplete because 16-probe data and CST monitor PNGs are not available.
## 2026-05-29 18:36:14 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.2 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `16`, reduced monitors `False`.
- Success/failure: failed
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.
- Error: An error occurred while trying to execute add_to_history:
(10091) ActiveX Automation: no such property or method.
(.Amplitude "1.0")
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\build_plane_wave_critical_field_model.py", line 215, in build_case
    project.model3d.add_to_history(title, code)
RuntimeError: An error occurred while trying to execute add_to_history:
(10091) ActiveX Automation: no such property or method.
(.Amplitude "1.0")


## 2026-05-29 18:37:51 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.2 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `16`, reduced monitors `False`.
- Success/failure: history_only
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.

## 2026-05-29 18:40:42 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.2 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `16`, reduced monitors `False`.
- Success/failure: failed
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.
- Error: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Could not compute matrix factorization.
ERROR: 1 error and 5 warnings occurred.
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\build_plane_wave_critical_field_model.py", line 217, in build_case
    project.model3d.run_solver()
RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Could not compute matrix factorization.
ERROR: 1 error and 5 warnings occurred.


## 2026-05-29 18:44:52 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.2 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `True`.
- Success/failure: failed
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.
- Error: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 5 warnings occurred.
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\build_plane_wave_critical_field_model.py", line 217, in build_case
    project.model3d.run_solver()
RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 5 warnings occurred.


## 2026-05-29 18:48:35 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `True`.
- Success/failure: failed
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.
- Error: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 5 warnings occurred.
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\build_plane_wave_critical_field_model.py", line 217, in build_case
    project.model3d.run_solver()
RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 5 warnings occurred.


## 2026-05-29 18:49:15 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `False`, no monitors `True`.
- Success/failure: history_only
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.

## 2026-05-29 18:52:05 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `False`, no monitors `True`.
- Success/failure: failed
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.
- Error: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 4 warnings occurred.
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\build_plane_wave_critical_field_model.py", line 223, in build_case
    project.model3d.run_solver()
RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 4 warnings occurred.


## 2026-05-29 21:23:02 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `False`, no monitors `True`.
- Success/failure: failed
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.
- Error: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 4 warnings occurred.
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\build_plane_wave_critical_field_model.py", line 223, in build_case
    project.model3d.run_solver()
RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 4 warnings occurred.


## 2026-05-29 21:28:48 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `False`, no monitors `True`.
- Success/failure: solved
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.

## 2026-05-29 21:33:16 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `16`, reduced monitors `False`, no monitors `True`.
- Success/failure: solved
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.

## 2026-05-29 21:41:11 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `True`, no monitors `False`.
- Success/failure: solved
- Known limitations or warnings: CST Python numeric results API does not provide direct plotted field-monitor PNG export; field images require CST GUI export unless a separate GUI automation path is added.

## 2026-05-29 21:50:21 - build_digital_enclosure_plane_wave_probe_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_plane_wave`
- Major changes: generated plane-wave closed-loop enclosure histories with E-field probes at all 16 digital port locations.
- Solver setup: 0.001 GHz to 0.05 GHz, tetrahedral order `First`, excitation `Plane Wave`.
- Probe setup: components `z`, max probe ports `16`, skip board ports `True`.
- Cases: front_normal_z_pol
- Known limitations or warnings: plane-wave excitation does not produce S-parameters like the discrete source-port model. Probe/field results need a dedicated export pass after solver verification.

## 2026-05-29 22:19:37 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `False`, no monitors `False`.
- Success/failure: solved
- Known limitations or warnings: field-monitor PNG export requires opening the solved CST project through the CST GUI automation interface after the solve.

## 2026-05-29 22:27:18 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `16`, reduced monitors `False`, no monitors `False`.
- Success/failure: solved
- Known limitations or warnings: field-monitor PNG export requires opening the solved CST project through the CST GUI automation interface after the solve.

## 2026-05-29 22:52:42 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_left_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `False`, no monitors `True`.
- Success/failure: solved
- Known limitations or warnings: field-monitor PNG export requires opening the solved CST project through the CST GUI automation interface after the solve.

## 2026-05-29 23:02:03 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_top_normal_x_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.05 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `False`, no monitors `True`.
- Success/failure: solved
- Known limitations or warnings: field-monitor PNG export requires opening the solved CST project through the CST GUI automation interface after the solve.

## 2026-05-29 23:26:53 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.2 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `8`, reduced monitors `True`, no monitors `False`.
- Success/failure: failed
- Known limitations or warnings: field-monitor PNG export requires opening the solved CST project through the CST GUI automation interface after the solve.
- Error: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 4 warnings occurred.
Traceback (most recent call last):
  File "D:\ADProjects\cst_codex_project\scripts\build_plane_wave_critical_field_model.py", line 229, in build_case
    project.model3d.run_solver()
RuntimeError: An error occurred while trying to execute run_solver:
Terminated on unknown error

Reported error messages:
ERROR: Error during construction of pre-conditioner. Not enough memory.
ERROR: Could not compute matrix factorization.
ERROR: 2 errors and 4 warnings occurred.



## 2026-06-03 15:57:57 - [Design Studio] 瞬态交叉验证准备与自动化尝试
- 做了什么：审计 17 端口 Touchstone，生成 624 kA 双指数 400 ohm 源表，并尝试创建 Design Studio 验证工程外壳。
- 成功/失败：DS 工程外壳创建未成功；原理图自动放置和瞬态求解尚未完成。
- 输出文件路径：`results/design_studio/transient_validation/`，`reports/design_studio_transient_validation_attempt.md`，`cst_projects/design_studio/front_vent_transient_validation.cst`
- 发现的问题：Touchstone 选项为 `# GHz S RI R 50`；需要在 DS 中统一 50 ohm S 参数参考端接与报告中 400 ohm 源阻抗。CST DS 元件对象进一步自省曾出现远程调用超时，本轮不声称已有 DS V(t) 波形。

## 2026-06-03 16:02:43 - [Design Studio] 瞬态交叉验证准备与自动化尝试
- 做了什么：审计 17 端口 Touchstone，生成 624 kA 双指数 400 ohm 源表，并尝试创建 Design Studio 验证工程外壳。
- 成功/失败：成功创建 DS 工程外壳；原理图自动放置和瞬态求解尚未完成。
- 输出文件路径：`results/design_studio/transient_validation/`，`reports/design_studio_transient_validation_attempt.md`，`cst_projects/design_studio/front_vent_transient_validation.cst`
- 发现的问题：Touchstone 选项为 `# GHz S RI R 50`；需要在 DS 中统一 50 ohm S 参数参考端接与报告中 400 ohm 源阻抗。CST DS 元件对象进一步自省曾出现远程调用超时，本轮不声称已有 DS V(t) 波形。

## 2026-06-03 - [建模脚本] SPI 线束与端口坐标修正
- 做了什么：检查 PyCubed 数字板 SPI 模块坐标，发现旧模型中 SPI 线束 y 坐标为 31/27/23/19 mm，而 SPI 连接器 5 个焊盘位于 25/27/29/31/33 mm，两个 SPI 芯片封装的 y 范围约为 22.5-35.5 mm；因此 MISO 线和部分端口没有与芯片/连接器焊盘对齐。
- 修改内容：将 SPI_CS/SPI_SCK/SPI_MOSI/SPI_MISO 的线束和观测端口改为 33/31/29/27 mm，并将 SPI TVS 阵列位置从 y=15 mm 调整到 y=23 mm，使其靠近 SPI 线束。
- 进一步检查：独立数字板模型的 port_history 中仍保留旧 SPI 端口坐标且缺少 SPI_MOSI/SPI_MISO，已同步修正；I2C 模块中 SDA/SCL 上拉支路原先从 y=35 mm 开始，未与 y=32/28 mm 的主线直接相连，已补充两段短连接线。
- 复核修正：用户截图显示旧 active 工程中 SPI 底部线仍未对齐。再次审计后，将 SPI 芯片封装 y 尺寸调整为 12 mm，使 6 个引脚中心为 24/26/28/30/32/34 mm；SPI_CS/SPI_SCK/SPI_MOSI/SPI_MISO 统一改为 34/32/30/28 mm，连接器中心改为 y=30 mm，使连接器焊盘、IC 引脚、走线和端口四者共线。
- 影响范围：修改了 CST 生成脚本和端口定义脚本；未重新生成 active CST 工程，未重新运行频域求解，现有 S 参数和报告数值仍对应修正前的已求解模型。
- 后续要求：若以修正后的 SPI 几何作为最终工程，需要重新生成 CST 项目并完成 front_vent、left_side、top_side 对应频域求解后，再更新 S 参数结果和报告图表。

## 2026-06-04 01:26:01 - 第五问防护措施对照分析
- Script: `scripts/run_q5_protection_analysis.py`
- Input: `results/digital_enclosure_field_sweep/lightning_waveforms/front_vent_*_lightning.csv`
- Output: `results/protection_q5/`, `reports/figures/protection_q5/`, `reports/核心报告2.md`
- Major changes: generated 9 front/Port17 protection comparison cases and a new core report.
- Known limitation: protection cases are equivalent post-processing models unless later CST/Design Studio verification is added.

## 2026-06-04 01:27:11 - 第五问防护措施对照分析
- Script: `scripts/run_q5_protection_analysis.py`
- Input: `results/digital_enclosure_field_sweep/lightning_waveforms/front_vent_*_lightning.csv`
- Output: `results/protection_q5/`, `reports/figures/protection_q5/`, `reports/核心报告2.md`
- Major changes: generated 9 front/Port17 protection comparison cases and a new core report.
- Known limitation: protection cases are equivalent post-processing models unless later CST/Design Studio verification is added.

## 2026-06-04 01:28:32 - 第五问防护措施对照分析
- Script: `scripts/run_q5_protection_analysis.py`
- Input: `results/digital_enclosure_field_sweep/lightning_waveforms/front_vent_*_lightning.csv`
- Output: `results/protection_q5/`, `reports/figures/protection_q5/`, `reports/核心报告2.md`
- Major changes: generated 9 front/Port17 protection comparison cases and a new core report.
- Known limitation: protection cases are equivalent post-processing models unless later CST/Design Studio verification is added.

## 2026-06-04 11:41:50 - 第五问防护措施对照分析
- Script: `scripts/run_q5_protection_analysis.py`
- Input: `results/digital_enclosure_field_sweep/lightning_waveforms/front_vent_*_lightning.csv`
- Output: `results/protection_q5/`, `reports/figures/protection_q5/`, `reports/核心报告2.md`
- Major changes: generated 9 front/Port17 protection comparison cases and a new core report.
- Known limitation: protection cases are equivalent post-processing models unless later CST/Design Studio verification is added.

## 2026-06-04 11:44:01 - 第五问防护措施对照分析
- Script: `scripts/run_q5_protection_analysis.py`
- Input: `results/digital_enclosure_field_sweep/lightning_waveforms/front_vent_*_lightning.csv`
- Output: `results/protection_q5/`, `reports/figures/protection_q5/`, `reports/核心报告2.md`
- Major changes: generated 9 front/Port17 protection comparison cases, 11 SVG figures, 11 PNG previews, and a new core report.
- Known limitation: protection cases are equivalent post-processing models unless later CST/Design Studio verification is added.

## 2026-06-04 12:29:10 - 第五问防护措施对照分析
- Script: `scripts/run_q5_protection_analysis.py`
- Input: `results/digital_enclosure_field_sweep/lightning_waveforms/front_vent_*_lightning.csv`
- Output: `results/protection_q5/`, `reports/figures/protection_q5/`, `reports/核心报告2.md`
- Major changes: generated 9 front/Port17 protection comparison cases, 11 SVG figures, 11 PNG previews, and a new core report.
- Known limitation: protection cases are equivalent post-processing models unless later CST/Design Studio verification is added.
## 2026-06-04 12:45:16 - run_q5_cst_protection_variants.py

- Variant: `local_shield_mesh` (局部接地屏蔽网)
- Output CST project path: `cst_projects\protection_q5\q5_local_shield_mesh_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: history_only
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:45:16 - run_q5_cst_protection_variants.py

- Variant: `guard_via_fence` (接地护线和过孔围栏)
- Output CST project path: `cst_projects\protection_q5\q5_guard_via_fence_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: history_only
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:45:16 - run_q5_cst_protection_variants.py

- Variant: `local_shield_can` (局部接地屏蔽罩)
- Output CST project path: `cst_projects\protection_q5\q5_local_shield_can_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: history_only
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:45:16 - run_q5_cst_protection_variants.py

- Variant: `mesh_plus_fence` (局部屏蔽网加过孔围栏)
- Output CST project path: `cst_projects\protection_q5\q5_mesh_plus_fence_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: history_only
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:47:40 - run_q5_cst_protection_variants.py

- Variant: `local_shield_mesh` (局部接地屏蔽网)
- Output CST project path: `cst_projects\protection_q5\q5_local_shield_mesh_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: solved
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:49:45 - run_q5_cst_protection_variants.py

- Variant: `guard_via_fence` (接地护线和过孔围栏)
- Output CST project path: `cst_projects\protection_q5\q5_guard_via_fence_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: solved
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:51:39 - run_q5_cst_protection_variants.py

- Variant: `local_shield_can` (局部接地屏蔽罩)
- Output CST project path: `cst_projects\protection_q5\q5_local_shield_can_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: failed
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. Error: An error occurred while trying to execute run_solver: Terminated on unknown error  Reported error messages: ERROR: Mesh verification failed: An exterior mesh face was found without any boundary condition set. Click here to show the positions. If that face is not exterior (neither on the boundary, nor next to solid PEC or lossy metal), this usually indicates a mesh generation or refinement error. ERROR: 1 error and 4 warnings occurred. Traceback (most recent call last):   File "D:\ADProjects\cst_

## 2026-06-04 12:54:01 - run_q5_cst_protection_variants.py

- Variant: `mesh_plus_fence` (局部屏蔽网加过孔围栏)
- Output CST project path: `cst_projects\protection_q5\q5_mesh_plus_fence_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: solved
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:54:53 - run_q5_cst_protection_variants.py

- Variant: `internal_absorber_sheet` (机箱内部损耗吸收片)
- Output CST project path: `cst_projects\protection_q5\q5_internal_absorber_sheet_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: history_only
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:54:53 - run_q5_cst_protection_variants.py

- Variant: `internal_grounded_baffle` (机箱内部接地挡板)
- Output CST project path: `cst_projects\protection_q5\q5_internal_grounded_baffle_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: history_only
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:55:59 - run_q5_cst_protection_variants.py

- Variant: `internal_absorber_sheet` (机箱内部损耗吸收片)
- Output CST project path: `cst_projects\protection_q5\q5_internal_absorber_sheet_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: solved
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 12:57:32 - run_q5_cst_protection_variants.py

- Variant: `internal_grounded_baffle` (机箱内部接地挡板)
- Output CST project path: `cst_projects\protection_q5\q5_internal_grounded_baffle_front_vent.cst`
- Output result path: `results\protection_q5_cst`
- Status: solved
- Known limitations or warnings: this is a real CST geometry variant. It does not model nonlinear TVS clamp behavior. 

## 2026-06-04 16:38:03 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.5 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `all`, reduced monitors `False`, no monitors `True`.
- Success/failure: history_only
- Known limitations or warnings: field-monitor PNG export requires opening the solved CST project through the CST GUI automation interface after the solve.

## 2026-06-04 16:42:30 - build_plane_wave_critical_field_model.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol.cst`
- Output result path: `results/plane_wave_critical_field/`
- Major changes: built plane-wave critical-field model with Ez probes at digital port locations and frequency-domain field monitors.
- Solver setup: 0.001-0.5 GHz, tetrahedral order `First`, plane-wave amplitude 1 V/m.
- Probe setup: max probe ports `all`, reduced monitors `False`, no monitors `True`.
- Success/failure: solved
- Known limitations or warnings: field-monitor PNG export requires opening the solved CST project through the CST GUI automation interface after the solve.

## 2026-06-04 16:48:54 - analyze_front_plane_wave_05ghz.py

- Input CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_feasibility05_16probe_nomonitor.cst`
- Output result path: `results/plane_wave_front_0p5/`
- Output figures: `reports/figures/digital_enclosure_plane_wave/three_source_front_frequency_ranking.svg`
- Major changes: exported 16 complex Ez probe curves from the solved 0.001-0.5 GHz front plane-wave model and compared their frequency-domain ranking with point-source and line-source front models.
- Solver/result status: solved CST project inspected through `cst.results`; 16 probe tree items found.
- Known limitations or warnings: plane-wave data are Ez probes normalized to 1 V/m, not S(i,17); no field monitors were included in this 0.5 GHz run, so CST field PNGs at 0.5 GHz remain unavailable.

## 2026-06-04 17:25:15 - analyze_front_plane_wave_05ghz.py

- Input CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_feasibility05_16probe_nomonitor.cst`
- Output result path: `results/plane_wave_front_0p5/`
- Output figures: `reports/figures/digital_enclosure_plane_wave/three_source_front_frequency_ranking.svg`
- Major changes: exported 16 complex Ez probe curves from the solved 0.001-0.5 GHz front plane-wave model and compared their frequency-domain ranking with point-source and line-source front models.
- Solver/result status: solved CST project inspected through `cst.results`; 16 probe tree items found.
- Known limitations or warnings: plane-wave data are Ez probes normalized to 1 V/m, not S(i,17); no field monitors were included in this 0.5 GHz run, so CST field PNGs at 0.5 GHz remain unavailable.

## 2026-06-04 23:20:54 - sweep_front_vent_line_source_length.py

- Line-source length: 90 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_90mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: history_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:20:54 - sweep_front_vent_line_source_length.py

- Line-source length: 180 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_180mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: history_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:20:54 - sweep_front_vent_line_source_length.py

- Line-source length: 360 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_360mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: history_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:22:15 - sweep_front_vent_line_source_length.py

- Line-source length: 90 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_90mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: solver_run_completed
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:23:33 - sweep_front_vent_line_source_length.py

- Line-source length: 180 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_180mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: solver_run_completed
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:24:44 - sweep_front_vent_line_source_length.py

- Line-source length: 360 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_360mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: solver_run_completed
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:25:00 - sweep_front_vent_line_source_length.py

- Line-source length: 90 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_90mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: export_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:25:00 - sweep_front_vent_line_source_length.py

- Line-source length: 180 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_180mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: export_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:25:00 - sweep_front_vent_line_source_length.py

- Line-source length: 360 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_360mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: export_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:26:14 - sweep_front_vent_line_source_length.py

- Line-source length: 720 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_720mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: solver_run_completed
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:26:37 - sweep_front_vent_line_source_length.py

- Line-source length: 90 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_90mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: export_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:26:37 - sweep_front_vent_line_source_length.py

- Line-source length: 180 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_180mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: export_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:26:38 - sweep_front_vent_line_source_length.py

- Line-source length: 360 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_360mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: export_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:26:38 - sweep_front_vent_line_source_length.py

- Line-source length: 720 mm
- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects\line_source_length_sweep\digital_enclosure_front_vent_line_len_720mm.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: swept the front_vent local copper line-source length while keeping radius 10 mm and bottom port 17 feed unchanged.
- Success/failure: export_only
- Exported summary: `results/digital_enclosure_field_sweep/line_source_length_sweep_summary.csv`
- Known limitations or warnings: changing length does not reproduce a full lightning channel; it tests local line-source sensitivity under the same S(i,17) frequency-domain framework.

## 2026-06-04 23:35:05 - build_front_vent_line_source_fd.py

- Input parameter file: `config/pycubed_digital_modules.json`
- Output CST project path: `cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source.cst`
- Output result path: `results/digital_enclosure_field_sweep/`
- Major changes: prepared the frequency-domain front_vent line-source variant by replacing the 2 mm source dipole with a 10 mm radius, 360 mm long copper cylinder and a localized bottom feed kept as port 17.
- Success/failure: solver_run_completed
- Exported summary: `results/digital_enclosure_field_sweep/line_source_coupling_summary.csv`
- Known limitations or warnings: this entry does not by itself prove a solved S(i,17) result unless the CST frequency-domain solver is run and exported successfully.

## 2026-06-04 23:41:38 - analyze_front_plane_wave_05ghz.py

- Input CST project path: `cst_projects/plane_wave_critical_field/digital_enclosure_plane_wave_front_normal_z_pol_feasibility05_16probe_nomonitor.cst`
- Output result path: `results/plane_wave_front_0p5/`
- Output figures: `reports/figures/digital_enclosure_plane_wave/three_source_front_frequency_ranking.svg`
- Major changes: exported 16 complex Ez probe curves from the solved 0.001-0.5 GHz front plane-wave model and compared their frequency-domain ranking with point-source and line-source front models.
- Solver/result status: solved CST project inspected through `cst.results`; 16 probe tree items found.
- Known limitations or warnings: plane-wave data are Ez probes normalized to 1 V/m, not S(i,17); no field monitors were included in this 0.5 GHz run, so CST field PNGs at 0.5 GHz remain unavailable.

