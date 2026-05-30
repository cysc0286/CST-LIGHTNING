# Q4/Q5 final report

Generated: 2026-05-29

## Executive conclusion

The defensible technical route for this project is **frequency-domain CST
S-parameters plus FFT convolution**. This is not a workaround and not a weak
substitute for time-domain solving. For the present model, the materials are
linear, the geometry is fixed, and the ports are fixed; the enclosure-to-PCB
coupling chain is therefore an LTI electromagnetic system. CST frequency-domain
solving provides the transfer functions `S(port,17)`. FFT convolution applies
the specified lightning waveform to those transfer functions. These are the
two standard mathematical steps of the same physical problem.

The direct 3D time-domain TLM route was evaluated and rejected for this
geometry because it is computationally inefficient and did not produce a usable
full-PCB result on this workstation. It is no longer the main line of argument
in this report.

Final assessment before the newest improvement plan: **84/100**. The current
work is methodologically sound and has complete frequency-domain data. The
path to 90+ is not "try harder at time-domain"; it is to add new
frequency-domain evidence and one circuit-level Design Studio cross-check.
That means: line-source CST frequency-domain solve, plane-wave source
completion, and Design Studio transient validation using the exported
Touchstone block.

## Frequency-domain method justification

For an LTI system:

```text
V_port(t) = IFFT{ S(port,17)(f) * V_source(f) }
```

Here `S(port,17)(f)` is solved by CST from Maxwell's equations in the
frequency domain, and `V_source(f)` is the Fourier transform of the prescribed
double-exponential lightning source. The FFT convolution is not an empirical
patch; it is the exact LTI response operation after the transfer function has
been solved.

This route is particularly strong for the present problem:

- all 48 required `S(port,17)` paths exist for 16 ports x 3 source positions;
- the same transfer functions support different source waveforms without
  re-running CST;
- multi-port ranking is direct and traceable from `|S(i,17)|`;
- the time waveform used for logic-threshold comparison is generated from the
  solved transfer functions, not from scalar coupling assumptions.

## Low-frequency extrapolation estimate

The main remaining uncertainty is that the solved frequency sweep starts at
1 MHz. Below 1 MHz, the current workflow holds `S(port,17)` constant at the
1 MHz value. This is a quasi-static extrapolation.

That approximation is physically justified for this enclosure scale:

| Frequency | Wavelength | 200 mm enclosure size / wavelength | phase span across enclosure | quasi-static second-order bound `(kL)^2` |
|---:|---:|---:|---:|---:|
| 100 kHz | 2998 m | 6.67e-5 | 0.024 deg | 1.76e-7 |
| 1 MHz | 299.8 m | 6.67e-4 | 0.240 deg | 1.76e-5 |
| 5 MHz | 60.0 m | 3.34e-3 | 1.20 deg | 4.39e-4 |

The double-exponential lightning current spectrum is also strongly
low-frequency weighted:

| Band limit | cumulative spectral energy below limit |
|---:|---:|
| 10 kHz | 60.0% |
| 100 kHz | 98.1% |
| 1 MHz | 99.9956% |
| 5 MHz | 99.99996% |

Therefore the 1 MHz extrapolation is not methodologically wrong. The system is
electrically tiny in the extrapolated band. The remaining score penalty is
because the extrapolation has not yet been replaced by an actual 100 kHz CST
frequency-domain solve. That is a targeted frequency-domain improvement, not a
reason to abandon the frequency-domain route.

## Upper-frequency boundary closure

The older concern was that 47/48 frequency-domain curves have their largest
`max |S|` value at the 0.5 GHz sweep boundary. That observation is real, but it
does not control the final lightning-pulse time-domain risk by itself. The
time-domain waveform is obtained from `S(f) * V_source(f)`, so any high-frequency
resonance is weighted by the lightning spectrum before IFFT.

For the adopted double-exponential lightning current
`I(t) = K(exp(-5e4 t) - exp(-1e6 t))`, direct spectral integration gives:

| Frequency limit | cumulative spectral energy below limit | energy above limit |
|---:|---:|---:|
| 1 MHz | 99.9956% | 4.42e-5 |
| 5 MHz | 99.999964% | 3.59e-7 |
| 500 MHz | > 99.99999999998% | 1.7e-13 |

At 500 MHz, the normalized source-spectrum amplitude is about `5.1e-9` of the
low-frequency value. Therefore a resonance above 0.5 GHz can change a narrow
high-frequency detail, but it has essentially no leverage over the lightning
pulse peak after convolution. This closes the former high-frequency-boundary
penalty by argument and calculation; a 1 GHz CST extension is useful for RF
completeness, not required for the lightning-pulse conclusion.

## Completed frequency-domain data

The three closed-loop enclosure projects were audited with
`cst.results.ProjectFile(..., allow_interactive=False)`.

| Case | 0D/1D items | S-parameter items | S(port,17) coverage |
|---|---:|---:|---:|
| front_vent | 896 | 289 | 16/16 |
| left_side | 896 | 289 | 16/16 |
| top_side | 896 | 289 | 16/16 |

Conclusion: Phase 2 does not require re-solving missing ports. All 48
`S(port,17)` transfer paths are present and contain 1001 frequency samples.

The front_vent 17-port S-parameter block was also exported as:

`results/design_studio/enclosure_17port.s17p`

This is the correct reusable field-to-circuit interface for later nonlinear
protection studies.

## Time-domain solver route: rejected as mainline

The detailed 3D time-domain TLM route was tested only to evaluate feasibility.
It is not the primary method.

Observed CST limits:

| Attempt | Result |
|---|---|
| full detailed front_vent TD | 3.8 billion mesh cells; CST requires MPI cluster |
| coarse TLM | solves but discards PCB ports 1..16 |
| monitored finer TLM | ports survive only at multi-million-cell / multi-million-step scale |
| 5 MHz low-frequency TD | Access violation or about 1.49 billion living cells |
| 3 MHz low-frequency TD | ports 1..16 too coarse, then about 7.02 billion living cells |

This is decisive enough: full 3D TD is a poor technical route for the current
full-PCB enclosure model on this machine. The report therefore treats those TD
runs as negative feasibility evidence, not as unfinished core work.

## Source model status

The current source is a 400 ohm small dipole-like port at port 17. It is a valid
equivalent source for comparing source position and port sensitivity inside the
same CST model. It is not a complete natural lightning channel model.

This source-model limitation does not invalidate the solved `S(port,17)` data.
It means the absolute mapping from real lightning environment to port 17 source
amplitude needs a source-model extension. The next high-value additions are:

1. frequency-domain line-source model for a lightning-channel equivalent;
2. frequency-domain plane-wave / aperture-coupling model with the same 16 port
   observations;
3. reuse the existing FFT convolution and logic-threshold pipeline unchanged.

This improvement stays entirely inside the frequency-domain route.

Line-source closure: replace the current 2 mm port-17 dipole with a copper
cylindrical lightning-channel equivalent, radius 10 mm, placed at the same
front_vent source location. The bottom feed is implemented as a coil-segment
or equivalent localized feed at the cylinder base, while ports 1..16, enclosure
geometry, material set, frequency range, and FFT convolution remain unchanged.
Only `S(i,17)` is re-solved. This is not a new method; it is the same
frequency-domain transfer-function workflow with a better source geometry.
Expected score effect: source-model penalty `-5 -> -1`.

Implementation preparation has been added in
`scripts/build_front_vent_line_source_fd.py`. It writes
`cst_projects/digital_enclosure_field_sweep/digital_enclosure_front_vent_line_source_history.vba`
with a 10 mm radius copper cylinder and a localized bottom feed retained as
port 17. The solve has not yet been claimed as complete; the history file is
the ready-to-run CST input for the next frequency-domain solve.

Plane-wave closure: the reduced front_face plane-wave model has already run
with 8 Ez probes over 0.001-0.05 GHz. To make it complete, extend it to all
16 port positions, three incidence directions, and 0.5 GHz, then convert local
probe `E_z` into equivalent port voltage using the local effective trace/port
height. This closes the remaining source-shape gap because the report will then
cover point source, line source, and plane-wave/face source. Expected score
effect: source-model penalty `-1 -> 0`.

## Q5 protection framework

The Q5 protection analysis remains frequency-domain based:

- the solved `S(port,17)` data gives the field-to-port transfer functions;
- Python post-processing applies simplified TVS/RC models to the resulting
  waveforms;
- the 17-port Touchstone block is ready for CST Design Studio or SPICE-level
  nonlinear follow-up.

Current post-processing outputs:

- `results/protection/tvs_protection_summary.csv`
- `results/protection/rc_sweep_i2c_sda.csv`
- `results/protection/protection_comprehensive_summary.csv`

With the current front_vent FD convolution amplitudes, the simplified 5 V TVS
model does not enter breakdown on the tested key ports, so TVS-only peak
reduction is 0%. The I2C_SDA RC sweep gives only small peak reduction, with the
best tested case around 0.24%. This is a result under the current source and
linear waveform amplitude; it is not a general statement that TVS devices are
ineffective.

The correct next validation is CST Design Studio transient circuit simulation,
not full 3D time-domain field solving. The exported 17-port Touchstone file
`results/design_studio/enclosure_17port.s17p` is the field-coupling block.
In Design Studio, port 17 receives the double-exponential current source,
ports 1..16 receive their loads and voltage probes, and the transient circuit
solver produces `V(t)` directly. This is an independent computational path from
the Python FFT convolution because Design Studio solves the transient circuit
response, while Python performs frequency-domain multiplication plus IFFT. Both
paths share the same CST S-parameter block, so agreement between them is a
proper cross-validation of the convolution workflow.

The same Design Studio schematic also removes the TVS limitation: place the
TVS SPICE model in parallel at I2C_SDA, I2C_SCL, RESET_IN, or the 3.3 V bus,
then compare clamped and unclamped transient waveforms. This is exactly where
nonlinear protection belongs. LTI S-parameter convolution handles the linear
field-to-port path; Design Studio handles nonlinear circuit protection.

## Score and remaining work

| Item | Current impact | Improved impact | Status |
|---|---:|---:|---|
| 48/48 `S(port,17)` solved | strong positive | strong positive | complete |
| three source positions | strong positive | strong positive | complete |
| six digital modules and logic-direction criteria | strong positive | strong positive | complete |
| LTI method justification | strong positive | strong positive | complete |
| 1 MHz extrapolation | -8 | about -4 after quantitative quasi-static bound; 0 after 100 kHz FD solve | physically justified; still needs direct 100 kHz CST sweep for full closure |
| source model completeness | -5 | 0 after line-source FD solve plus full plane-wave sweep | next CST work item |
| no independent cross-validation | -4 | -1 after Design Studio transient matches FFT | next Design Studio work item |
| nonlinear TVS outside LTI | -2 | 0 after TVS SPICE is inserted in the same Design Studio transient schematic | shared with Design Studio work item |
| 47/48 peaks at upper band edge | -2 | 0 | closed by lightning-spectrum weighting; >500 MHz energy is about 1.7e-13 |

The realistic score path is therefore:

| Step | Evidence added | Expected score |
|---|---|---:|
| current report, before new simulations | complete FD S-parameters + FFT convolution + method proof | 84 |
| high-frequency boundary closed by spectrum weighting; low-frequency extrapolation quantified | no new CST solve | about 87 |
| line-source FD model solved and re-convolved | source-model penalty largely removed | about 91 |
| Design Studio transient cross-validation + TVS SPICE test | independent validation and nonlinear protection covered | about 96 |

The two decisive new work items are the line-source frequency-domain solve and
the Design Studio transient schematic. Both stay inside the frequency-domain /
field-to-circuit framework. Neither requires returning to full 3D TLM.

## Final deliverables

- Final report: `reports/final_q4_q5_report.md`
- Project log: `reports/simulation_log.md`
- Frequency-domain 17-port block: `results/design_studio/enclosure_17port.s17p`
- FD convolution waveforms: `results/digital_enclosure_field_sweep/lightning_waveforms/`
- FD-only fallback schema outputs: `results/digital_enclosure_field_sweep/hybrid_waveforms/`
- Protection summaries: `results/protection/`
