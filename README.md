# Radar Detection and Estimation System

> **A Software-Based Radar Signal Processing and Target Detection Platform**
>
> A modular radar signal processing platform for target detection, range and Doppler estimation using statistical signal processing techniques.

This README is a living document. It is written **milestone by milestone**: every time a milestone is finished, the theory, mathematical model, algorithm, implementation notes, validation and results are **appended** below. Nothing is removed or shortened when a new milestone is added.

## Project status

| Milestone | Title | Status |
| --------- | ----- | ------ |
| M1 | Radar fundamentals and waveform generation | In progress |
| M2 | Target and channel simulation | Planned |
| M3 | Receiver and matched filtering | Planned |
| M4 | Doppler processing | Planned |
| M5 | Statistical detection | Planned |
| M6 | Parameter estimation | Planned |
| M7 | Advanced scenarios and validation | Planned |
| M8 | Integration and demonstration | Planned |

> **Simulation only.** All parameters in this project are simulation parameters. This is a signal-processing study done entirely in software. It is not a design or recommendation for building or operating a transmitting radar.

---

## Table of contents

1. [Introduction](#1-introduction)
2. [Problem statement](#2-problem-statement)
3. [What are we building?](#3-what-are-we-building)
4. [Project objectives](#4-project-objectives)
5. [Radar technology selection](#5-radar-technology-selection)
6. [Initial radar configuration](#6-initial-radar-configuration)
7. [Software architecture](#7-software-architecture)
8. [Repository structure](#8-repository-structure)
9. [Development roadmap](#9-development-roadmap)
10. [Validation strategy](#10-validation-strategy)
11. [Deliberately left for later](#11-deliberately-left-for-later)
12. [Working methodology](#12-working-methodology)
13. [Getting started](#13-getting-started)
14. [Milestone log](#milestone-log)

---

## 1. Introduction

Radar detection is a standard application of **detection and estimation theory**. A radar transmits a known signal, listens for a reflection, and then has to answer two kinds of question:

- **Detection:** is a target present at all? (a binary decision under uncertainty)
- **Estimation:** if so, how far away is it and how fast is it moving along the line of sight? (parameter estimation)

The reflected signal can be extremely weak compared with background noise, so neither question can be answered by simply looking at the received waveform. Statistical signal processing gives us the tools: hypothesis testing and the Neyman-Pearson criterion for detection, and maximum likelihood estimation and the Cramer-Rao lower bound for estimation.

This project treats the topic as an **engineering product** rather than a collection of scripts. We define requirements first, design the architecture, implement individual modules, validate each one mathematically, and finally integrate everything into a working detection and estimation application.

| Item | Choice |
| ---- | ------ |
| Project name | Radar Detection and Estimation System |
| Primary language | Python |
| Numerical processing | NumPy, SciPy |
| Visualization | Matplotlib |
| Testing | Pytest |
| Development | GitHub and VS Code |
| Optional independent validation | MATLAB |
| Initial platform | Laptop |
| Hardware requirement | None |
| Initial radar model | Monostatic radar |
| Primary outputs | Range and radial velocity |

## 2. Problem statement

Design and implement a radar signal-processing system that can **detect targets in noisy radar observations and estimate their distance and radial velocity**.

The same ideas apply to aircraft detection with radar and submarine detection with sonar. Only the propagation medium, carrier frequency and noise environment change, while the detection and estimation mathematics stays the same.

## 3. What are we building?

### 3.1 Operating principle

For the first implementation we simulate a **monostatic** radar, meaning the transmitter and receiver are at the same position.

1. The radar transmits a known waveform.
2. The signal travels towards a target.
3. The target reflects part of the transmitted energy.
4. The radar receives the reflected signal.
5. The receiver processes the signal in the presence of noise.
6. The detector decides whether a target exists.
7. The estimator determines its range and radial velocity.

The received signal is not a clean copy of the transmitted signal. It may be very weak compared with background noise and interference, and our job is to recover useful information from that observation.

### 3.2 Mathematical model

We use a complex baseband model. For a single target:

$$
r(t) = \alpha\, s(t-\tau)\, e^{j 2\pi f_D t} + n(t)
$$

| Variable | Meaning |
| -------- | ------- |
| $r(t)$ | Received signal |
| $s(t)$ | Transmitted waveform |
| $\alpha$ | Complex target reflection coefficient |
| $\tau$ | Signal propagation delay |
| $f_D$ | Doppler frequency |
| $n(t)$ | Additive noise |

The two quantities we want to estimate are:

$$
R = \frac{c\,\tau}{2}, \qquad v = \frac{\lambda f_D}{2}
$$

where $c$ is the speed of light and $\lambda$ is the radar wavelength. The factor of two comes from the round-trip propagation. Both relations are derived in Milestone 2. Later the model is extended to multiple targets, clutter and interference.

### 3.3 Demonstration scenario

The final demonstration simulates several targets and asks the system to find them in one noisy received signal:

| Target | Actual range | Actual radial velocity |
| ------ | ------------ | ---------------------- |
| Target 1 | 2,000 m | 15 m/s |
| Target 2 | 5,000 m | -8 m/s |
| Target 3 | 8,000 m | 25 m/s |

The estimates will have errors, and we will quantify them. These values are illustrative test scenarios, not promised detector performance.

## 4. Project objectives

Measurable objectives, rather than vague goals such as "implement radar detection":

| ID | Objective | Expected outcome |
| -- | --------- | ---------------- |
| O1 | Radar waveform generation | Generate realistic complex radar signals |
| O2 | Radar channel simulation | Model delay, Doppler, attenuation and noise |
| O3 | Signal detection | Determine target presence |
| O4 | Range estimation | Estimate target distance |
| O5 | Velocity estimation | Estimate radial velocity |
| O6 | Multiple target detection | Identify multiple targets |
| O7 | Performance evaluation | Measure detection and estimation accuracy |

A graphical visualization interface will be added to make the results understandable.

## 5. Radar technology selection

| Radar type | Principle | Complexity |
| ---------- | --------- | ---------- |
| Pulsed radar | Measures round-trip time delay | Medium |
| FMCW radar | Uses frequency variation to estimate range and velocity | Medium to High |
| Pulse-Doppler radar | Uses transmitted pulses and Doppler processing | High |
| Phased-array radar | Uses multiple antennas and beamforming | High |

**Selection: pulse-Doppler radar using LFM waveforms.**

We transmit Linear Frequency Modulated (LFM) pulses, also called chirps. The reasons:

- Matched filtering gives pulse compression.
- Pulse-to-pulse processing gives Doppler information.
- Range-Doppler processing locates targets in two dimensions.
- CFAR algorithms provide practical adaptive detection.
- It is an excellent platform for classical detection and estimation theory.

We do not implement all radar architectures at once. FMCW can be added as a separate extension after the initial system works.

## 6. Initial radar configuration

All modules share one configuration so that parameters are never hard-coded in several places.

| Parameter | Initial value |
| --------- | ------------- |
| Radar type | Monostatic pulse-Doppler |
| Carrier frequency | 10 GHz |
| Wavelength | 0.03 m |
| Waveform | LFM chirp |
| Bandwidth | 20 MHz |
| Pulse duration | 10 us |
| Pulse repetition frequency (PRF) | 5 kHz |
| Number of pulses | 64 |
| Sampling frequency | 40 MHz |
| Number of targets | Configurable |
| Noise model | Complex AWGN |
| Processing | Complex baseband IQ |

Throughout the project we use $c = 3\times10^{8}$ m/s (rounded), so that the numbers below come out clean.

### Why these values? Derived system limits

**A. Range resolution.** For an LFM waveform:

$$
\Delta R = \frac{c}{2B} = \frac{3\times10^{8}}{2\,(20\times10^{6})}
\quad\Rightarrow\quad
\boxed{\Delta R = 7.5\ \text{m}}
$$

Two targets separated by more than about this distance in range can potentially be distinguished, subject to SNR and processing conditions.

**B. Maximum unambiguous range.** A pulse must return before the next one is sent, so the round-trip time must be less than the pulse repetition interval $T_{PRI}=1/PRF$:

$$
R_{\max} = \frac{c}{2\,PRF} = \frac{3\times10^{8}}{2\,(5000)}
\quad\Rightarrow\quad
\boxed{R_{\max} = 30\ \text{km}}
$$

**C. Maximum unambiguous radial velocity.** Slow-time (pulse-to-pulse) processing samples the Doppler signal at the PRF, so the Doppler frequency must lie in $[-PRF/2,\ PRF/2]$. With $f_D = 2v/\lambda$:

$$
v_{\max} = \frac{\lambda\, PRF}{4} = \frac{0.03 \times 5000}{4}
\quad\Rightarrow\quad
\boxed{v_{\max} = 37.5\ \text{m/s}}
$$

These limits tell us what the simulated radar can and cannot measure without ambiguity. All three demonstration targets in section 3.3 lie inside them.

## 7. Software architecture

The project is divided into eight modules.

<p align="center">
  <img src="docs/images/system_architecture.svg" alt="System architecture: configuration feeds transmitter, target and propagation, and noise and clutter; then receiver, detection and estimation; then evaluation and visualization" width="100%">
</p>

| # | Module | Purpose |
| - | ------ | ------- |
| 1 | Configuration and scenario management | Keep all radar and simulation parameters in one place: carrier frequency, sampling frequency, bandwidth, pulse duration, PRF, number of pulses, SNR, target definitions and random seed |
| 2 | Radar transmitter | LFM chirp generation, pulse generation, pulse train generation, waveform and time-frequency visualization, all as complex samples |
| 3 | Target and propagation model | Each target has range, radial velocity, reflection coefficient and initial phase; the model adds propagation delay, Doppler shift, attenuation and multi-target reflections |
| 4 | Noise and clutter modelling | Complex AWGN, variable SNR, thermal noise, clutter and interference, introduced progressively; we start with AWGN and add clutter only after the basic detector is validated |
| 5 | Receiver and signal processing | Matched filtering, pulse compression, FFT, range processing, Doppler processing and range-Doppler map generation |
| 6 | Detection engine | Energy detector, matched-filter detector, Neyman-Pearson detector, CA-CFAR and OS-CFAR, compared on $P_d$, $P_{fa}$, missed detection, threshold and ROC curves |
| 7 | Parameter estimation | Range and velocity estimation, maximum likelihood estimation, bias, variance, mean squared error and the Cramer-Rao lower bound |
| 8 | Performance evaluation and visualization | Waveform and received-signal plots, matched-filter outputs, range-Doppler maps, CFAR maps, ROC curves, $P_d$ versus SNR, RMSE and execution times, plus a dashboard |

One important distinction: **CFAR is an adaptive thresholding technique, not a replacement for statistical hypothesis testing.** The Neyman-Pearson detector is optimal under its assumptions (known signal, known noise statistics), while CFAR keeps the false alarm rate steady when the noise level is not known or changes.

## 8. Repository structure

This is the **target architecture**. Modules are added progressively, so not every file exists yet.

```
radar-detection-estimation/
|
|-- README.md
|-- requirements.txt
|-- pyproject.toml
|-- .gitignore
|-- LICENSE
|
|-- configs/
|   |-- radar_config.py
|   `-- scenarios.py
|
|-- src/
|   `-- radar/
|       |-- __init__.py
|       |-- transmitter/        waveform.py
|       |-- target/             target_model.py
|       |-- channel/            propagation.py, noise.py, clutter.py
|       |-- receiver/           matched_filter.py, range_processing.py, doppler_processing.py
|       |-- detection/          energy_detector.py, matched_filter_detector.py,
|       |                       hypothesis_testing.py, cfar.py
|       |-- estimation/         range_estimator.py, velocity_estimator.py, performance_bounds.py
|       |-- evaluation/         metrics.py, roc.py, monte_carlo.py, benchmarking.py
|       `-- visualization/      signal_plots.py, range_doppler.py, detection_plots.py
|
|-- scripts/                    run_simulation.py, run_detection.py, run_evaluation.py, ...
|-- tests/                      one test file per module
|-- results/                    figures/, reports/
|-- docs/                       system_architecture.md, mathematical_model.md,
|                               algorithms.md, experiments.md
`-- app/                        dashboard.py
```

Architectural decisions:

- `src/radar/` holds reusable implementation code.
- `scripts/` holds executable experiment entry points.
- `tests/` validates individual modules.
- `docs/` explains mathematical concepts and system design.
- `results/` stores generated figures and reports.
- `app/` holds the future user interface.

## 9. Development roadmap

An 8-week plan, one milestone per week. We can move faster or slower, but we do not compromise on validation.

| # | Milestone | Content | Deliverable |
| - | --------- | ------- | ----------- |
| M1 | Radar fundamentals and waveform generation | Pulse radar and LFM waveforms, complex chirp generation, sampling and pulse repetition, time and frequency plots | Working radar transmitter |
| M2 | Target and channel simulation | Target reflection, propagation delay, Doppler shift, multiple targets, complex AWGN | Realistic synthetic radar observations |
| M3 | Receiver and matched filtering | Matched filter, pulse compression, delay estimation, range resolution validation | Working range detection chain |
| M4 | Doppler processing | Multi-pulse processing, slow-time FFT, range-Doppler maps, peak identification | Two-dimensional range-Doppler processing |
| M5 | Statistical detection | Binary hypothesis testing, Neyman-Pearson, CA-CFAR, OS-CFAR, ROC curves, $P_d$ and $P_{fa}$ | Statistical target detection engine |
| M6 | Parameter estimation | Range, Doppler and velocity estimation, errors, maximum likelihood, CRLB comparison | Target parameter estimation engine |
| M7 | Advanced scenarios and validation | Multiple and closely spaced targets, low SNR, clutter, interference, Monte Carlo, runtime benchmarks | Validated radar processing system |
| M8 | Integration and demonstration | Integrate modules, dashboard, detections and estimates display, performance reports, documentation | End-to-end radar detection and estimation application |

## 10. Validation strategy

A bright spot on a plot does not prove the detector works. Every module is checked against mathematics and controlled experiments.

| Test | Expected validation |
| ---- | ------------------- |
| Noiseless single target | Correct range and velocity |
| No target | No systematic target detection |
| High SNR | High detection probability |
| Low SNR | Degraded detection performance |
| Two separated targets | Two distinguishable detections |
| Two closely spaced targets | Resolution limitations become measurable |
| Different noise powers | Threshold behaviour is understood |
| Monte Carlo simulation | Statistically reliable performance estimates |

**Performance metrics**

$$
P_d = \frac{\text{correct detections}}{\text{actual target trials}}, \qquad
P_{fa} = \frac{\text{false detections}}{\text{no-target trials}}
$$

$$
RMSE_R = \sqrt{\frac{1}{N}\sum_{i=1}^{N}\left(\hat R_i - R_i\right)^2}, \qquad
RMSE_v = \sqrt{\frac{1}{N}\sum_{i=1}^{N}\left(\hat v_i - v_i\right)^2}
$$

We use reproducible random seeds, analytical test cases and independent tests for each module.

## 11. Deliberately left for later

These are potential extensions, not part of the initial implementation:

| Extension | Why it can wait |
| --------- | --------------- |
| Kalman filtering | Requires tracking across successive observations |
| Multi-target tracking | Requires data association and track management |
| Machine learning | The classical detector should be our baseline |
| Phased-array processing | Requires antenna-array modelling |
| FMCW radar | A different waveform and processing chain |
| Real SDR hardware | Requires additional equipment and regulatory considerations |
| Real radar data | Can be introduced after the synthetic pipeline is validated |

A particularly interesting extension is to run the algorithms on real recorded radar data and see how well the simulated algorithms generalize.

## 12. Working methodology

For every module we follow the same sequence:

1. **Understand the underlying theory:** the physical principle and the mathematical equations.
2. **Derive the mathematical model:** define all variables, dimensions, assumptions and limitations.
3. **Design the algorithm:** see how the equations translate into a processing algorithm.
4. **Implement in Python:** modular, readable and reusable code.
5. **Test and validate:** compare results with expected analytical behaviour.
6. **Document:** the theory, derivations, processing flow and results are appended to this README after each milestone.

## 13. Getting started

```bash
git clone https://github.com/sahil-kumar-yadav/radar-detection-estimation.git
cd radar-detection-estimation

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .                   # makes the `radar` package importable

pytest                             # run the test suite
```

---

# Milestone log

Each milestone below is appended when it is completed.
