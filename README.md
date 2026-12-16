# Radar Detection and Estimation System

> **A Software-Based Radar Signal Processing and Target Detection Platform**
>
> A modular radar signal processing platform for target detection, range and Doppler estimation using statistical signal processing techniques.

This README is a living document. It is written **milestone by milestone**: every time a milestone is finished, the theory, mathematical model, algorithm, implementation notes, validation and results are **appended** below. Nothing is removed or shortened when a new milestone is added.

## Project status

| Milestone | Title | Status |
| --------- | ----- | ------ |
| M1 | Radar fundamentals and waveform generation | Complete |
| M2 | Target and channel simulation | Complete |
| M3 | Receiver and matched filtering | Complete |
| M4 | Doppler processing | Complete |
| M5 | Statistical detection | Complete |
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

- [Milestone 1: Radar fundamentals and waveform generation](#milestone-1--radar-fundamentals-and-waveform-generation)
- [Milestone 2: Target and channel simulation](#milestone-2--target-and-channel-simulation)
- [Milestone 3: Receiver and matched filtering](#milestone-3--receiver-and-matched-filtering)
- [Milestone 4: Doppler processing and the range-Doppler map](#milestone-4--doppler-processing-and-the-range-doppler-map)
- [Milestone 5: Statistical detection: Neyman-Pearson, ROC and CFAR](#milestone-5--statistical-detection-neyman-pearson-roc-and-cfar)

---

# Milestone 1 — Radar fundamentals and waveform generation

**Deliverable:** a working radar transmitter that produces a complex baseband LFM pulse and a coherent 64-pulse train, with the derived radar limits, plots and automated tests.

| Item | Value |
| ---- | ----- |
| Code | `configs/radar_config.py`, `src/radar/transmitter/waveform.py`, `src/radar/visualization/signal_plots.py` |
| Entry point | `scripts/run_waveform_demo.py` |
| Tests | `tests/test_config.py`, `tests/test_waveform.py` (28 tests, all passing) |
| Figures | `results/figures/m1_*.png` |

## M1.0 Learning roadmap

The sub-topics are ordered so that each one only uses ideas from the ones before it:

1. **Complex baseband (IQ) signals.** Everything later is written as complex numbers, so we start with why.
2. **Pulse radar timing.** PRI, PRF, duty cycle, maximum range and blind range. This fixes the time structure the waveform must fit into.
3. **Why a chirp? Range resolution and pulse compression.** The motivation for choosing LFM instead of a plain pulse.
4. **The LFM chirp.** Phase, instantaneous frequency and chirp rate, derived from the requirement "frequency grows linearly".
5. **Sampling the chirp.** Turning the continuous formula into the array our code generates.
6. **Spectrum of the chirp.** Checks that the signal really occupies a band of width $B$.
7. **Pulse train and the data matrix.** Repeating the pulse so that Doppler can be measured later (M4).
8. **Autocorrelation: a preview of pulse compression.** A first check that the waveform has the property we chose it for. The full matched filter is derived in M3.

Sub-topics 1 to 3 explain the need, 4 to 7 build the waveform, and 8 validates it.

---

## M1.1 Complex baseband (IQ) signals

**Problem it solves.** The radar carrier is 10 GHz, but the information (the pulse shape and its delay) only occupies about 20 MHz around it. Sampling the carrier directly would need more than 20 GS/s. Complex baseband removes the carrier and keeps only the part that carries information.

**Terms.**
- *Carrier* $f_c$: the high-frequency sinusoid that is transmitted, here 10 GHz.
- *Baseband*: the signal after shifting its band down to be centred on 0 Hz.
- *I and Q*: the in-phase (real) and quadrature (imaginary) parts of the complex baseband signal.
- *Complex envelope* $s(t)=I(t)+jQ(t)$: the complex baseband signal.

**Formula and derivation.** The real signal on the antenna is

$$
x(t) = \operatorname{Re}\{\, s(t)\, e^{j2\pi f_c t} \,\}
$$

Write $s(t)=I(t)+jQ(t)$ and use $e^{j\theta}=\cos\theta + j\sin\theta$ with $\theta = 2\pi f_c t$:

$$
\begin{aligned}
x(t) &= \operatorname{Re}\{(I + jQ)(\cos\theta + j\sin\theta)\} \\
     &= \operatorname{Re}\{ I\cos\theta + jI\sin\theta + jQ\cos\theta - Q\sin\theta \} \\
     &= I(t)\cos(2\pi f_c t) - Q(t)\sin(2\pi f_c t)
\end{aligned}
$$

So the antenna signal is built from two baseband signals $I$ and $Q$ riding on a cosine and a (negative) sine carrier. In the frequency domain, with $S(f)$ the spectrum of $s(t)$:

$$
X(f) = \tfrac{1}{2}\left[\, S(f-f_c) + S^{*}(-f-f_c) \,\right]
$$

The first term is $S(f)$ moved up to $+f_c$, the second is its mirror image at $-f_c$. Both carry the same information, so we keep only $S(f)$. Since $S(f)$ is nonzero only for $|f|\le B/2$, complex samples at rate $f_s \ge B$ are enough, while a real passband signal would need $f_s \ge 2(f_c + B/2)$.

**Plain-English meaning and tiny example.**
- A complex signal can have a spectrum on one side only. A tone $e^{j2\pi (5\,\text{MHz})\,t}$ has energy only at $+5$ MHz, whereas the real $\cos(2\pi (5\,\text{MHz})\,t)$ has energy at both $+5$ and $-5$ MHz. That sign information is what lets a radar later tell an approaching target (positive Doppler) from a receding one (negative Doppler).
- Our numbers: complex baseband needs $f_s \ge 20$ MHz (we use 40 MS/s), while direct passband sampling would need $2(10\,\text{GHz}+10\,\text{MHz}) = 20.02$ GS/s, about 500 times more.
- Check with the tone: at $f_s=40$ MHz the 5 MHz tone advances its phase by $2\pi\cdot 5/40=\pi/4$ per sample.

**Sanity checks.**
- *Power:* $\lvert s\rvert^2 = I^2+Q^2$. For our chirp this must equal 1 at every sample. The test `test_constant_modulus` confirms $\lvert s\rvert = 1$ to $10^{-12}$. Agreed.
- *Second method:* expanding $\operatorname{Re}\{se^{j\theta}\}$ by hand (above) and by the identity $\operatorname{Re}\{z\}=(z+z^*)/2$ both give the same $I\cos\theta - Q\sin\theta$ form. Agreed.

**Key result.**

$$
\boxed{\,x(t)=I(t)\cos(2\pi f_c t)-Q(t)\sin(2\pi f_c t),\qquad s(t)=I(t)+jQ(t),\qquad f_s \ge B\,}
$$

---

## M1.2 Pulse radar timing

**Problem it solves.** A monostatic radar uses one antenna for transmitting and receiving, so it must alternate: send a short pulse, then listen for echoes, then send the next pulse. We need to know what this does to the ranges we can see.

**Terms.**
- *Pulse width* $T$: how long one pulse lasts (10 us).
- *PRI*: pulse repetition interval, the time from the start of one pulse to the start of the next.
- *PRF*: pulse repetition frequency, the number of pulses per second.
- *Duty cycle*: the fraction of time the radar is transmitting.
- *Fast time*: time measured inside one PRI (gives range).
- *Slow time*: the pulse index $m$, i.e. time measured from pulse to pulse (gives Doppler).
- *CPI*: coherent processing interval, the group of pulses processed together (64 pulses).

**Formulas and derivation.**

$$
T_{PRI} = \frac{1}{PRF}, \qquad \text{duty cycle} = \frac{T}{T_{PRI}} = T\cdot PRF
$$

An echo from a target at range $R$ travels to the target and back, a distance $2R$, at speed $c$:

$$
\tau = \frac{2R}{c}
$$

*Maximum unambiguous range.* The echo must come back before the next pulse is sent, otherwise we cannot tell which pulse it belongs to. So $\tau < T_{PRI}$:

$$
\frac{2R_{\max}}{c} = T_{PRI}
\;\Rightarrow\;
R_{\max} = \frac{c\,T_{PRI}}{2} = \frac{c}{2\,PRF}
$$

*Blind range.* While the transmitter is on, the receiver cannot listen. An echo that arrives during the pulse is lost, so we need $\tau \ge T$:

$$
\frac{2R_{\min}}{c} = T
\;\Rightarrow\;
R_{\min} = \frac{c\,T}{2}
$$

**Plain-English meaning and tiny numerical example.**

| Quantity | Calculation | Value |
| -------- | ----------- | ----- |
| PRI | $1/5000$ | 200 us |
| Duty cycle | $10\,\mu s/200\,\mu s$ | 5 % |
| $R_{\max}$ | $3\times10^{8}/(2\cdot 5000)$ | 30 km |
| $R_{\min}$ | $3\times10^{8}\cdot 10^{-5}/2$ | 1.5 km |
| CPI | $64 \times 200\,\mu s$ | 12.8 ms |

Range ambiguity example: a target at $R = 35$ km has $\tau = 2(35000)/(3\times10^{8}) = 233.3\ \mu s$. That is $33.3\ \mu s$ after the next pulse was sent, so it appears at $c(33.3\ \mu s)/2 = 5$ km. The radar would report 5 km, 30 km too close.

**Sanity checks.**
- The demonstration targets at 2, 5 and 8 km all lie between $R_{\min}=1.5$ km and $R_{\max}=30$ km, so none is blind or ambiguous. Agreed.
- *Limiting case and trade-off:* lowering the PRF raises $R_{\max}$, but it lowers the Doppler limit $v_{\max}=\lambda PRF/4$ (derived in the README introduction). Multiplying the two removes PRF:

$$
R_{\max}\,v_{\max} = \frac{c}{2\,PRF}\cdot\frac{\lambda\,PRF}{4} = \frac{c\,\lambda}{8}
$$

  With our numbers: $30000 \times 37.5 = 1.125\times10^{6}$ and $c\lambda/8 = 3\times10^{8}\cdot 0.03/8 = 1.125\times10^{6}$. Agreed. This is the classic range-Doppler ambiguity trade-off: no PRF makes both limits large.

**Key result.**

$$
\boxed{\,R_{\max}=\frac{c}{2\,PRF}=30\ \text{km},\qquad R_{\min}=\frac{cT}{2}=1.5\ \text{km},\qquad R_{\max}v_{\max}=\frac{c\lambda}{8}\,}
$$

---

## M1.3 Why a chirp? Range resolution and pulse compression

**Problem it solves.** We want two things that seem to conflict:
1. A *long* pulse, because detection depends on the pulse energy $E \propto T$ (more energy, easier to see a weak echo in noise).
2. A *fine range resolution*, which seems to need a *short* pulse.

**Terms.**
- *Range resolution* $\Delta R$: the smallest range separation at which two targets can still be told apart.
- *Pulse compression*: transmitting a long coded pulse and processing the echo so that it behaves like a very short pulse.
- *Time-bandwidth product* $BT$: bandwidth times pulse width, a measure of how much compression is possible.

**Derivation.** Two echoes overlap and merge if they arrive closer in time than the shortest feature the signal can show. A signal of bandwidth $B$ cannot have features shorter than about $1/B$, so the echoes are separable when

$$
\Delta\tau \gtrsim \frac{1}{B}
$$

Two targets separated by $\Delta R$ produce echoes separated by $\Delta\tau = 2\Delta R/c$ (the round-trip factor again). Substituting:

$$
\frac{2\,\Delta R}{c} = \frac{1}{B}
\;\Rightarrow\;
\Delta R = \frac{c}{2B}
$$

For a plain rectangular pulse the bandwidth is roughly $B\approx 1/T$, so $\Delta R = cT/2$: resolution is tied to pulse length, hence the conflict. If instead we **modulate** the pulse so that its bandwidth is much larger than $1/T$, resolution is set by $B$ and energy by $T$, independently. A linear frequency sweep is the simplest such modulation.

**Plain-English meaning and tiny example.**
- Plain 10 us pulse: $\Delta R = cT/2 = 1500$ m.
- LFM pulse with the same 10 us length and $B = 20$ MHz: $\Delta R = c/(2B) = 7.5$ m.
- The improvement factor is the time-bandwidth product:

$$
\frac{cT/2}{c/(2B)} = BT = (20\times10^{6})(10\times10^{-6}) = 200
$$

**Sanity check (limiting case).** If $BT=1$ (a plain pulse, $B=1/T$), then $c/(2B) = cT/2$, so the LFM formula reduces to the plain-pulse result. Agreed.

**Key result.**

$$
\boxed{\,\Delta R=\frac{c}{2B}=7.5\ \text{m},\qquad \text{compression ratio}=BT=200\,}
$$

---

## M1.4 The LFM chirp: phase and instantaneous frequency

**Problem it solves.** We need an actual formula for a pulse whose frequency moves linearly across the band $B$ during the time $T$.

**Terms.**
- *Instantaneous frequency* $f(t)$: how fast the phase is turning at time $t$, defined by $f(t)=\frac{1}{2\pi}\frac{d\varphi}{dt}$.
- *Chirp rate* $k$: how fast the frequency changes, in Hz per second.
- *Up-chirp / down-chirp*: frequency increasing / decreasing with time.

**Derivation.** The pulse is centred on $t=0$, lasts $T$, and the frequency must sweep from $-B/2$ to $+B/2$. A straight line through those end points is

$$
f(t) = k\,t, \qquad k = \frac{B}{T}, \qquad -\frac{T}{2}\le t < \frac{T}{2}
$$

Check the end points: $f(\pm T/2) = \pm kT/2 = \pm B/2$. Good.

The phase is the integral of the frequency (from $f = \frac{1}{2\pi}\frac{d\varphi}{dt}$ we get $\varphi(t) = 2\pi\int f\,dt$):

$$
\varphi(t) = 2\pi\int_{0}^{t} k\,t'\,dt' = 2\pi k\,\frac{t^{2}}{2} = \pi k\,t^{2}
$$

(the integration constant is set to zero, an arbitrary choice of starting phase). Therefore the complex baseband pulse is

$$
s(t) = \exp\!\left(j\pi k\,t^{2}\right) = \cos(\pi k t^2) + j\sin(\pi k t^2), \qquad -\frac{T}{2}\le t<\frac{T}{2}
$$

Verify by differentiating: $\frac{d\varphi}{dt} = 2\pi k t$, so $f = \frac{1}{2\pi}\cdot 2\pi k t = kt$. Matches the requirement. For a down-chirp use $-k$.

Because $\lvert e^{j\varphi}\rvert = 1$ the magnitude is constant: $I^2+Q^2=\cos^2+\sin^2 = 1$.

**Plain-English meaning and tiny numerical example.**
- $k = 20\times10^{6}/10\times10^{-6} = 2\times10^{12}$ Hz/s, which is 2 MHz of sweep per microsecond.
- At $t = 3\ \mu s$: frequency $f = (2\times10^{12})(3\times10^{-6}) = 6$ MHz; phase $\varphi = \pi(2\times10^{12})(3\times10^{-6})^2 = 18\pi$ rad.
- The waveform plot shows the effect: near $t=0$ the frequency is near 0 so $I$ and $Q$ change slowly, and towards the pulse edges they oscillate faster (up to 10 MHz).

**Sanity checks.**
- *Second method (numerical):* we compute the instantaneous frequency from the generated samples as the phase difference between consecutive samples, $f \approx \Delta\varphi\, f_s/2\pi$. For a quadratic phase this difference is exactly the midpoint slope: $\Delta\varphi = \pi k (t_1^2 - t_0^2) = \pi k (t_1-t_0)(t_1+t_0) = 2\pi k\, t_{mid}/f_s$, so $f = k\,t_{mid}$. The test `test_instantaneous_frequency_is_linear_with_slope_k` confirms this to a relative error of $10^{-9}$. Agreed.
- *End points:* the measured frequency starts at $-9.975$ MHz and ends at $+9.925$ MHz. These are $k\,t_{mid}$ of the first and last sample pair, and the small asymmetry is because the sample grid runs from $-T/2$ to $T/2 - 1/f_s$. Agreed.

**Key result.**

$$
\boxed{\,s(t)=e^{\,j\pi k t^{2}},\quad f(t)=kt,\quad k=\frac{B}{T}=2\times10^{12}\ \text{Hz/s}\,}
$$

---

## M1.5 Sampling the chirp

**Problem it solves.** A computer stores a finite list of numbers, so the continuous pulse has to be sampled without losing information.

**Terms.**
- *Sampling frequency* $f_s$: samples per second (40 MS/s).
- *Aliasing*: a frequency above the Nyquist limit appearing as a wrong, lower frequency.
- *Oversampling factor*: $f_s/B$.

**Derivation.** The number of samples in one pulse and the sample times are

$$
N = f_s\,T = (40\times10^{6})(10\times10^{-6}) = 400, \qquad
t_n = \frac{n}{f_s} - \frac{T}{2}, \qquad n = 0,1,\dots,N-1
$$

$$
s[n] = \exp\!\left(j\pi k\, t_n^{2}\right)
$$

No aliasing requires the highest frequency in the signal to stay inside the sampled band. For complex samples the band is $(-f_s/2, f_s/2]$ and the signal's highest frequency magnitude is $B/2$:

$$
\frac{B}{2} \le \frac{f_s}{2} \;\Rightarrow\; f_s \ge B
$$

Equivalently, the phase must advance by less than $\pi$ per sample. The largest phase step is at the pulse edge, where $f = B/2$:

$$
\Delta\varphi_{\max} = 2\pi\,\frac{B/2}{f_s} = 2\pi\cdot\frac{10\times10^{6}}{40\times10^{6}} = \frac{\pi}{2} < \pi
$$

**Plain-English meaning and tiny example.**
- We have 2 samples per $1/B$, so the oversampling factor is $f_s/B = 2$.
- The sample spacing in range is $c/(2f_s) = 3.75$ m, so each 7.5 m resolution cell is covered by 2 range samples.
- The code refuses $f_s<B$ and refuses a non-integer $f_sT$ (with `ValueError`).

**Sanity checks.**
- *Limiting case:* if $f_s = B$ the maximum phase step becomes $\pi$, the edge of the allowed range. Below that, phase unwrapping would fail and the measured frequency would fold back. Our value $\pi/2$ leaves a safety margin of a factor of two. Agreed.
- *Second method:* the measured frequency (from unwrapped phase) rises monotonically from $-9.975$ to $+9.925$ MHz with no jumps, which is only possible if no step exceeded $\pi$. Agreed (`test_frequency_sweeps_minus_to_plus_half_bandwidth`).

**Key result.**

$$
\boxed{\,N=f_sT=400,\qquad f_s\ge B,\qquad \Delta\varphi_{\max}=\frac{\pi B}{f_s}=\frac{\pi}{2}\,}
$$

---

## M1.6 Spectrum of the chirp

**Problem it solves.** We chose the chirp to occupy a bandwidth $B$. The spectrum tells us whether the generated signal really does, and how its energy is spread.

**Terms.**
- *Spectrum* $S(f)$: the Fourier transform of the pulse, $S(f)=\int s(t)e^{-j2\pi f t}dt$.
- *Fresnel ripple*: the small ripples in the in-band spectrum caused by the sudden start and end of the pulse.
- *Parseval's theorem*: the energy in time equals the energy in frequency, $\int \lvert s\rvert^2 dt = \int \lvert S\rvert^2 df$.

**Derivation.**

$$
S(f) = \int_{-T/2}^{T/2} e^{\,j\pi k t^{2}}\; e^{-j2\pi f t}\,dt
= \int_{-T/2}^{T/2} e^{\,j\left(\pi k t^{2} - 2\pi f t\right)}\,dt
$$

Complete the square in the exponent:

$$
\pi k t^{2} - 2\pi f t
= \pi k\left(t^{2} - \frac{2f}{k}\,t\right)
= \pi k\left(t - \frac{f}{k}\right)^{2} - \frac{\pi f^{2}}{k}
$$

Substituting back, and pulling out the part that does not depend on $t$:

$$
S(f) = e^{-j\pi f^{2}/k}\int_{-T/2}^{T/2} e^{\,j\pi k\,(t - f/k)^{2}}\,dt
$$

The remaining integral is a Fresnel integral. Its value is controlled by whether the point $t = f/k$ (where the integrand stops oscillating) lies inside the integration interval:

- If $\lvert f/k\rvert < T/2$, i.e. $\lvert f\rvert < kT/2 = B/2$, the integrand's slowly varying region is inside the interval. For $BT \gg 1$ the rest of the integral nearly cancels out, and the integral is approximately the full Fresnel value $\int_{-\infty}^{\infty} e^{j\pi k u^{2}}du = \dfrac{e^{j\pi/4}}{\sqrt{k}}$.
- If $\lvert f\rvert > B/2$ the point lies outside, only oscillating parts remain and the integral is small.

Therefore

$$
\lvert S(f)\rvert^{2} \approx \frac{1}{k} = \frac{T}{B} \quad \text{for } \lvert f\rvert < \frac{B}{2}, \qquad \text{small otherwise}
$$

**Plain-English meaning and tiny example.** The chirp spends $1/k$ seconds in each hertz of its sweep, so each hertz of the band receives the same energy $1/k = T/B$. That is why the spectrum is flat. For our numbers $T/B = 10^{-5}/(2\times10^{7}) = 5\times10^{-13}$ J/Hz per unit amplitude squared.

**Sanity checks.**
- *Parseval (second method):* energy in frequency $\approx \frac{T}{B}\cdot B = T$, and energy in time is $\int \lvert s\rvert^2 dt = 1\cdot T = T$. They match. Agreed. (The test `test_pulse_train_energy_scales_with_number_of_pulses` checks the time-domain energy sample by sample.)
- *Measured flatness:* inside 90 % of the nominal band the spectrum stays within 2.75 dB of its peak (Fresnel ripple), and outside 120 % of the band it is below $-19$ dB. Agreed (`test_spectrum_is_flat_in_band_and_low_out_of_band`).
- *Measured bandwidth:* 90 % of the energy lies in 17.8 MHz, 95 % in 18.7 MHz and 99 % in 20.6 MHz, i.e. $1.03\,B$. Agreed with $B=20$ MHz. The small excess and the ripple are finite-$BT$ effects that shrink as $BT$ grows.

**Key result.**

$$
\boxed{\,\lvert S(f)\rvert^{2}\approx\frac{T}{B}\ \ (\lvert f\rvert<B/2),\qquad S(f)=e^{-j\pi f^{2}/k}\int_{-T/2}^{T/2}e^{\,j\pi k(t-f/k)^{2}}dt\,}
$$

---

## M1.7 Pulse train and the data matrix

**Problem it solves.** One pulse gives range. To measure Doppler (velocity) we need to watch how the echo's phase changes from pulse to pulse, so the radar transmits many identical pulses, with the same starting phase each time. This is called a *coherent* pulse train.

**Terms.**
- *Coherent*: every pulse starts with the same phase, so phase changes in the echoes come from the target only.
- *Data matrix* $X[m,n]$: row $m$ is the PRI number (slow time), column $n$ the sample inside the PRI (fast time).

**Construction.** One row is the pulse followed by zeros (the listening window):

$$
x_m[n] = \begin{cases} s[n], & 0 \le n < N \\ 0, & N \le n < N_{PRI}\end{cases},
\qquad N_{PRI} = \frac{f_s}{PRF} = 8000
$$

All 64 rows are identical, giving a matrix of size $64\times 8000$. Flattening it row by row, `train.ravel()`, gives the continuous transmitted stream, in which pulse $m$ starts at sample $m\,N_{PRI}$, i.e. at time $m\cdot 200\ \mu s$.

**Numerical example.**
- Matrix size: $64\times 8000 = 512{,}000$ complex samples, about 8.2 MB in double precision.
- Transmitted energy: $64\times 400 = 25{,}600$ (unit amplitude), $64$ times that of one pulse.
- Radar is on for 400 of every 8000 samples: duty cycle $400/8000 = 5\%$.

**Sanity checks.**
- Pulse start positions are exactly $0, 8000, 16000, \dots$ samples (`test_pulse_train_pulse_starts_are_one_pri_apart`). Agreed.
- Every row equals the pulse followed by exact zeros (`test_pulse_train_rows_are_identical_pulse_then_zeros`). Agreed.
- Total energy equals $64\times$ the single-pulse energy (`test_pulse_train_energy_scales_with_number_of_pulses`). Agreed.

**Key result.**

$$
\boxed{\,X \in \mathbb{C}^{64\times 8000},\qquad x_m[n]=s[n]\ \text{for}\ n<400,\ \ 0\ \text{otherwise}\,}
$$

---

## M1.8 Autocorrelation: a preview of pulse compression

**Problem it solves.** In M1.3 we claimed the chirp can behave like a very short pulse of width about $1/B$. This is the check of that claim. The full receiver (matched filter) is derived in M3. Here we only examine the waveform's autocorrelation, because the matched filter output for a single echo is exactly this function.

**Terms.**
- *Autocorrelation* $R(\tau)=\int s(t)\,s^{*}(t-\tau)\,dt$: how much the pulse resembles a delayed copy of itself.
- *Mainlobe*: the central peak. *Sidelobes*: the smaller peaks beside it.
- *Peak sidelobe level (PSL)*: height of the largest sidelobe relative to the mainlobe, in dB.
- $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$.

**Derivation.** Take $\tau \ge 0$. The two pulses overlap for $t\in[-T/2+\tau,\ T/2]$, a length of $T-\tau$. Inside the overlap:

$$
s(t)\,s^{*}(t-\tau) = e^{j\pi k t^{2}}\,e^{-j\pi k (t-\tau)^{2}}
= e^{\,j\pi k\left(t^{2} - t^{2} + 2t\tau - \tau^{2}\right)}
= e^{-j\pi k\tau^{2}}\; e^{\,j2\pi k\tau\, t}
$$

The $t^2$ terms cancel, leaving a plain complex exponential in $t$. Integrating over the overlap, whose centre is $t_c$ and length is $L=T-\tau$:

$$
R(\tau) = e^{-j\pi k\tau^{2}}\int_{t_c-L/2}^{t_c+L/2} e^{\,j2\pi k\tau\, t}\,dt
= e^{-j\pi k\tau^{2}}\, e^{\,j2\pi k\tau\, t_c}\; L\,\operatorname{sinc}(k\tau L)
$$

Taking the magnitude (the phase factors have magnitude 1) and using symmetry for $\tau<0$:

$$
\lvert R(\tau)\rvert = (T-\lvert\tau\rvert)\,\Big\lvert \operatorname{sinc}\!\big(k\tau\,(T-\lvert\tau\rvert)\big)\Big\rvert
\;\approx\; T\,\big\lvert\operatorname{sinc}(B\tau)\big\rvert \quad (\lvert\tau\rvert \ll T)
$$

where the approximation uses $k\tau T = B\tau$.

**Plain-English meaning and tiny numerical example.**
- The peak is at $\tau=0$ and its first null is at $B\tau = 1$, i.e. $\tau = 1/B = 50$ ns. Compare that with the 10 us pulse: the pulse has been "compressed" by the factor $10\ \mu s/50\ \text{ns} = 200 = BT$.
- In range, 50 ns corresponds to $c\cdot 50\,\text{ns}/2 = 7.5$ m, which is the resolution $\Delta R$ from M1.3.
- The first sidelobe of a sinc is about $-13.3$ dB. Such sidelobes can hide weak targets next to strong ones; windowing, which reduces them at the cost of a wider mainlobe, is a later topic.

**Sanity checks.** We compare the exact formula $\lvert R\rvert/T$ with the autocorrelation computed from the generated samples. At $f_s = 40$ MS/s the lag steps are $25$ ns, i.e. $B\tau = 0.5, 1.0, 1.5,\dots$:

| Lag (samples) | $B\tau$ | Theory $\lvert\operatorname{sinc}(B\tau)\rvert$ | Measured |
| ------------- | ------- | ------------------------------------------------ | -------- |
| 0 | 0 | 1 | 1.0000 |
| 1 | 0.5 | $2/\pi = 0.6366$ | 0.6366 |
| 2 | 1.0 | 0 (first null) | 0.0050 |
| 3 | 1.5 | $2/(3\pi) = 0.2122$ | 0.2121 |

The measured values agree with the analytical ones. The small value 0.005 at the null comes from the factor $(T-\tau)$ and the finite pulse length. The sampled peak sidelobe is $20\log_{10}(0.2121) = -13.5$ dB, a little lower than the continuous $-13.3$ dB because the 25 ns lag grid does not land exactly on the sidelobe peak. Agreed (`test_autocorrelation_mainlobe_width_is_one_over_B`, `test_peak_sidelobe_is_about_minus_13_dB`).

**Key result.**

$$
\boxed{\,\lvert R(\tau)\rvert=(T-\lvert\tau\rvert)\,\big\lvert\operatorname{sinc}\!\big(k\tau(T-\lvert\tau\rvert)\big)\big\rvert\approx T\,\lvert\operatorname{sinc}(B\tau)\rvert,\quad \text{first null at }\tau=\tfrac{1}{B}=50\ \text{ns}\,}
$$

---

## M1.9 Implementation

**Configuration.** `configs/radar_config.py` defines the frozen dataclass `RadarConfig` (all inputs in SI units) and the instance `DEFAULT_CONFIG`. It validates inputs (positive values, $f_s \ge B$, $T < T_{PRI}$, integer sample counts) and exposes every derived quantity from this README as a property: `wavelength`, `pri`, `chirp_rate`, `time_bandwidth_product`, `duty_cycle`, `cpi`, `samples_per_pulse`, `samples_per_pri`, `range_resolution`, `max_unambiguous_range`, `min_range`, `max_unambiguous_velocity`, `doppler_resolution`, `velocity_resolution`. `cfg.summary()` prints them as a table.

**Waveform functions** (`src/radar/transmitter/waveform.py`):

| Function | Purpose |
| -------- | ------- |
| `lfm_chirp(bandwidth, pulse_width, fs, up=True, amplitude=1.0)` | One complex LFM pulse; returns the time axis and the samples |
| `instantaneous_frequency(s, fs)` | Frequency from the unwrapped phase difference |
| `single_pulse_in_pri(pulse, samples_per_pri)` | Pulse followed by zeros, one PRI long |
| `pulse_train(pulse, pri, n_pulses, fs)` | The $64\times 8000$ slow-time by fast-time matrix |
| `power_spectrum_db(s, fs)` | Zero-padded power spectrum in dB, peak normalised to 0 dB |
| `occupied_bandwidth(s, fs, fraction)` | Width of the centred band that holds a given fraction of the energy |

The library functions take explicit parameters rather than importing the configuration, so they stay reusable. Plot helpers live in `src/radar/visualization/signal_plots.py`.

**Run it.**

```bash
python scripts/run_waveform_demo.py      # prints the parameter table, saves results/figures/m1_*.png
pytest                                   # 28 tests
```

## M1.10 Validation summary

| Test group | What it proves | Result |
| ---------- | -------------- | ------ |
| Derived limits (`test_config.py`) | $\Delta R=7.5$ m, $R_{\max}=30$ km, $v_{\max}=37.5$ m/s, $N=400$, $N_{PRI}=8000$, $k=2\times10^{12}$, $BT=200$, $R_{\min}=1.5$ km, duty 5 %, velocity resolution 1.172 m/s | Pass |
| Input validation | $f_s<B$, pulse longer than PRI and non-integer sample counts are rejected; the config is immutable | Pass |
| Constant modulus | $\lvert s\rvert=1$ at every sample, and amplitude scaling works | Pass |
| Linear frequency law | Measured frequency equals $k\,t_{mid}$ ($10^{-9}$ relative error); sweeps $-B/2\to+B/2$; down-chirp has negative slope | Pass |
| Spectrum | 99 % bandwidth 20.6 MHz (between $B$ and $1.1B$); in-band ripple below 4 dB; out-of-band below $-15$ dB | Pass |
| Autocorrelation | Mainlobe first null at lag $1/B$ (2 samples); peak sidelobe $-13.5$ dB | Pass |
| Pulse train | Shape $64\times 8000$; identical rows; pulse starts 8000 samples apart; energy $=64\times$ pulse energy | Pass |

All 28 tests pass.

## M1.11 Results

| | |
| --- | --- |
| <img src="results/figures/m1_chirp_time_domain.png" alt="Chirp I, Q and magnitude" width="100%"> | <img src="results/figures/m1_instantaneous_frequency.png" alt="Instantaneous frequency" width="100%"> |
| **Time domain.** $I$ and $Q$ oscillate faster towards the pulse edges while the magnitude stays 1. | **Instantaneous frequency.** The measured line lies on the theory $f=kt$, from $-10$ to $+10$ MHz. |
| <img src="results/figures/m1_spectrum.png" alt="Chirp spectrum" width="100%"> | <img src="results/figures/m1_spectrogram.png" alt="Chirp spectrogram" width="100%"> |
| **Spectrum.** Flat to within about 3 dB over $\pm B/2$ (dashed), with Fresnel ripple. | **Spectrogram.** The chirp is a straight diagonal ridge in time-frequency. |
| <img src="results/figures/m1_pulse_train.png" alt="Pulse train" width="100%"> | <img src="results/figures/m1_autocorrelation.png" alt="Autocorrelation of the chirp" width="100%"> |
| **Pulse train.** 10 us pulses every 200 us (first four of 64). | **Autocorrelation.** A narrow peak with first null at $\pm 1/B = \pm 50$ ns and sidelobes near $-13.5$ dB. |

Printed parameter table for the default configuration:

```
Carrier frequency        : 10 GHz
Wavelength               : 0.03 m
Bandwidth                : 20 MHz
Pulse width              : 10 us
PRF / PRI                : 5 kHz / 200 us
Pulses per CPI           : 64
Sampling frequency       : 40 MHz
Chirp rate k = B/T       : 2.000e+12 Hz/s
Time-bandwidth product   : 200
Duty cycle               : 5 %
Samples per pulse / PRI  : 400 / 8000
Range resolution         : 7.5 m
Max unambiguous range    : 30 km
Blind range (c*T/2)      : 1500 m
Max unambiguous velocity : +/- 37.5 m/s
Velocity resolution      : 1.172 m/s
CPI duration             : 12.8 ms
```

## M1.12 Summary table of key results

| Quantity | Formula | Value |
| -------- | ------- | ----- |
| Wavelength | $\lambda=c/f_c$ | 0.03 m |
| PRI | $1/PRF$ | 200 us |
| Duty cycle | $T\cdot PRF$ | 5 % |
| Chirp rate | $k=B/T$ | $2\times10^{12}$ Hz/s |
| Time-bandwidth product | $BT$ | 200 |
| Samples per pulse | $f_sT$ | 400 |
| Samples per PRI | $f_s/PRF$ | 8000 |
| Range resolution | $c/(2B)$ | 7.5 m |
| Max unambiguous range | $c/(2PRF)$ | 30 km |
| Blind range | $cT/2$ | 1.5 km |
| Max unambiguous velocity | $\lambda PRF/4$ | 37.5 m/s |
| Velocity resolution | $\lambda PRF/(2N_p)$ | 1.172 m/s |
| Compressed pulse width | $1/B$ | 50 ns |
| Peak sidelobe (unweighted LFM) | $\approx -13.3$ dB | $-13.5$ dB measured |

## M1.13 Formula sheet

$$
x(t)=\operatorname{Re}\{s(t)e^{j2\pi f_ct}\},\qquad
s(t)=e^{\,j\pi kt^{2}},\ \ k=\frac{B}{T},\ \ f(t)=kt
$$

$$
\tau=\frac{2R}{c},\qquad R_{\max}=\frac{c}{2\,PRF},\qquad R_{\min}=\frac{cT}{2},\qquad
\Delta R=\frac{c}{2B},\qquad v_{\max}=\frac{\lambda\,PRF}{4}
$$

$$
N=f_sT,\qquad f_s\ge B,\qquad \lvert S(f)\rvert^{2}\approx\frac{T}{B},\qquad
\lvert R(\tau)\rvert\approx T\,\lvert\operatorname{sinc}(B\tau)\rvert
$$

## M1.14 Common mistakes and limitations

**Common mistakes**
- Forgetting the round-trip factor of 2 in $R=c\tau/2$ and $\Delta R = c/(2B)$.
- Using $f_s \ge 2B$ for complex (IQ) samples. The complex baseband condition is $f_s \ge B$.
- Making $T \ge T_{PRI}$, or $f_sT$ non-integer, so the pulse no longer fits the sample grid.
- Taking the pulse width $T$ as the range resolution. That is true only for an unmodulated pulse. For LFM it is $c/(2B)$.
- Measuring the frequency of a chirp with a spectrogram that removes the mean (`detrend`), which draws a false line at 0 Hz. This showed up in our first spectrogram and was fixed by switching detrending off.

**Limitations of Milestone 1**
- The waveform is ideal: no amplitude or phase errors, no hardware effects.
- No noise, targets or channel yet, so nothing is detected. The only validation is against analytical properties of the waveform.
- The sidelobes are unweighted, so the $-13.5$ dB sidelobes of the compressed pulse are the plain LFM value.

**Next: Milestone 2 (target and channel simulation).** Using this transmitter, we will derive and implement the received signal $r(t)=\alpha\,s(t-\tau)e^{j2\pi f_Dt}+n(t)$: propagation delay, Doppler shift, attenuation, multiple targets and complex AWGN.

---

# Milestone 2 — Target and channel simulation

**Deliverable:** realistic synthetic radar observations: a $64\times 8000$ complex data matrix containing delayed, Doppler-shifted and attenuated echoes of several moving targets plus receiver noise, with known ground truth.

| Item | Value |
| ---- | ----- |
| Code | `src/radar/target/target_model.py`, `src/radar/channel/{propagation,noise,simulator}.py`, `src/radar/constants.py`, `configs/scenarios.py` |
| Extended in M1 files | `lfm_pulse_at` added to `waveform.py` (evaluate the chirp at any time); `radar_config.py` now takes $c$ from `radar/constants.py` |
| Entry point | `scripts/run_channel_demo.py` |
| Tests | `tests/test_target_model.py`, `tests/test_channel.py` (38 new tests; 66 in total, all passing) |
| Figures | `results/figures/m2_*.png` |

## M2.0 Learning roadmap

1. **Target model and sign convention.** What a target is, and what positive velocity means.
2. **Propagation delay.** Where the echo lands in the data, including targets that move.
3. **Doppler shift.** How velocity becomes a phase change from pulse to pulse.
4. **The complete echo model.** One formula for many targets, and the approximations behind it.
5. **Attenuation: the radar equation.** How strong each echo is.
6. **Receiver noise and SNR.** Thermal noise, complex AWGN, and how to set an SNR.
7. **Putting it together.** The demonstration scenario and what the plots show.

The order follows the signal: first *where* an echo is (2), then *how its phase evolves* (3), then *both together* (4), then *how strong* (5), and finally *what it is buried in* (6).

---

## M2.1 Target model and sign convention

**Problem it solves.** The simulator needs a precise, minimal description of a target, and a fixed rule for the sign of velocity. Without that rule, a sign error between the simulator and the estimator (M6) would be hard to find.

**Terms.**
- *Point target:* a scatterer much smaller than the range resolution, described by a single range, velocity and reflection coefficient.
- *Radial velocity* $v$: the part of the target's velocity along the line of sight. Only this part affects range and Doppler.
- *Reflection coefficient* $\alpha = a\,e^{j\phi}$: the complex gain between the transmitted pulse and the echo. Its magnitude $a$ sets the echo strength and its phase $\phi$ is an arbitrary starting phase.

**Model.** Each `Target` holds `range_m` $=R_0$ (range when the first pulse is transmitted), `velocity_mps` $=v$, `amplitude` $=a$ and `phase_rad` $=\phi$. The velocity is constant, so the range at time $t$ is

$$
R(t) = R_0 - v\,t
$$

**Sign convention (used in the whole project).** $v>0$ means the target is **approaching** (range decreasing) and gives a **positive** Doppler frequency. $v<0$ means receding and gives negative Doppler.

**Plain-English meaning and tiny example.** A target at $R_0 = 2000$ m with $v=15$ m/s is at $2000 - 15(1) = 1985$ m after one second. A target at 5000 m with $v=-8$ m/s is at $5016$ m after 2 s.

**Sanity check.** The unit tests `test_range_changes_linearly_with_time` and `test_receding_target_range_grows` reproduce exactly these numbers. Agreed.

**Key result.**

$$
\boxed{\,R(t)=R_0-v\,t,\qquad v>0\ \Rightarrow\ \text{approaching},\ f_D>0\,}
$$

---

## M2.2 Propagation delay

**Problem it solves.** We must decide at which sample of the received data the echo of each pulse begins.

**Terms.**
- *Round-trip delay* $\tau$: time for the pulse to reach the target and come back.
- *Stop-and-hop approximation:* during one pulse and its round trip, the target is treated as frozen. It "hops" to a new range only between pulses.

**Derivation.** The pulse travels to the target (distance $R$) and back (another $R$) at speed $c$:

$$
\tau = \frac{2R}{c}, \qquad R = \frac{c\,\tau}{2}
$$

For a moving target, pulse $m$ leaves at $t_m = m\,T_{PRI}$. At that moment the range is $R_m = R_0 - v\,m\,T_{PRI}$ (stop-and-hop), so

$$
\tau_m = \frac{2R_m}{c} = \frac{2\left(R_0 - v\,m\,T_{PRI}\right)}{c}
$$

The echo of pulse $m$ therefore occupies the time interval $[\,t_m+\tau_m,\ t_m+\tau_m+T\,)$. In samples, it starts at index $\lceil (t_m+\tau_m) f_s \rceil$ and lasts $N=400$ samples. Because the chirp is an analytic formula, a delay that is **not** a whole number of samples costs nothing: we evaluate $s_0(t_n-\tau_m)$ directly at the sample times, with no interpolation.

**Why stop-and-hop is acceptable here.** Three checks with the fastest demo target, $v=25$ m/s:

| Effect | Calculation | Value | Compared with |
| ------ | ----------- | ----- | ------------- |
| Range change between two pulses | $v\,T_{PRI} = 25\times 200\,\mu s$ | 5 mm | $\Delta R = 7.5$ m |
| Range change during one CPI (64 pulses) | $v\,T_{CPI} = 25\times 12.8\,ms$ | 0.32 m | 4.3 % of one resolution cell |
| Range change during one pulse | $v\,T = 25\times10\,\mu s$ | 0.25 mm | $\lambda = 30$ mm |

The target stays in the same range cell for the whole CPI (*no range migration*), which is what makes slow-time Doppler processing possible in M4. The third row (a tiny motion within one pulse) only changes the echo's phase, and that effect is kept in the model through the Doppler term in M2.3 and M2.4.

**Plain-English meaning and tiny numerical example.** For the three demo targets:

| Target | Range | $\tau = 2R/c$ | Start sample $\tau f_s$ |
| ------ | ----- | ------------- | ----------------------- |
| 1 | 2000 m | 13.33 us | 533.33 |
| 2 | 5000 m | 33.33 us | 1333.33 |
| 3 | 8000 m | 53.33 us | 2133.33 |

None of the delays is a whole number of samples, so fractional delay is needed, and the exact-evaluation method handles it.

**Sanity checks.**
- A static target at 3000 m gives $\tau = 20$ us, which is exactly sample 800. The simulator's echo occupies samples 800 to 1199 (400 samples) in every row (`test_static_echo_position_and_amplitude`). Agreed.
- For a non-integer delay (3001.5 m) the echo energy is still 400 samples $\times\ a^2$ within one sample (`test_fractional_delay_keeps_energy`). Agreed.
- *Range ambiguity (second method):* a target at 35 km has $\tau = 233.33\,\mu s > T_{PRI}$. The simulator puts its echo in row 1 starting at sample 1334, which corresponds to 5002.5 m, i.e. 5 km within one range sample. This is the $35\ \text{km}\to 5\ \text{km}$ wrap-around predicted in M1.2 (`test_range_ambiguity_wraps_into_next_pri`). Agreed.

**Key result.**

$$
\boxed{\,\tau_m=\frac{2\left(R_0-v\,m\,T_{PRI}\right)}{c},\qquad \text{echo of pulse } m \text{ starts at sample } \lceil (m\,T_{PRI}+\tau_m)\,f_s\rceil\,}
$$

---

## M2.3 Doppler shift

**Problem it solves.** The delay tells us the range. To get velocity, we need to know how a moving target changes the echo. The answer is a phase that rotates from pulse to pulse at a rate proportional to the velocity.

**Terms.**
- *Doppler frequency* $f_D$: the frequency shift of the echo caused by the target's motion.
- *Down-conversion:* multiplying the received passband signal by $e^{-j2\pi f_c t}$ to move it to complex baseband (see M1.1).

**Derivation.** The transmitted passband signal is $\operatorname{Re}\{s(t)e^{j2\pi f_c t}\}$. The echo arrives with delay $\tau(t)$, so the received complex passband signal is $\alpha\, s(t-\tau(t))\,e^{j2\pi f_c (t-\tau(t))}$. After down-conversion the carrier $e^{j2\pi f_c t}$ cancels, leaving

$$
r(t) = \alpha\, s\big(t-\tau(t)\big)\; e^{-j2\pi f_c\,\tau(t)}
$$

The extra phase factor is $e^{-j2\pi f_c \tau(t)}$. For a target at $R(t)=R_0-vt$ (with $v\ll c$) the delay is $\tau(t)=2R(t)/c$. Substitute, and use $f_c/c = 1/\lambda$:

$$
\begin{aligned}
-2\pi f_c\,\tau(t) &= -2\pi f_c\,\frac{2\left(R_0-vt\right)}{c}\\
&= -\frac{4\pi R_0}{\lambda} + \frac{4\pi v}{\lambda}\,t\\
&= \varphi_0 + 2\pi\left(\frac{2v}{\lambda}\right)t
\end{aligned}
$$

The constant $\varphi_0=-4\pi R_0/\lambda$ is absorbed into the phase of $\alpha$. What is left is a complex tone in $t$ at frequency

$$
f_D = \frac{2v}{\lambda}, \qquad v = \frac{\lambda f_D}{2}
$$

So the echo is $r(t)=\alpha\,s(t-\tau)\,e^{j2\pi f_D t}$, the model from the README introduction. The phase advances ($f_D>0$) when $v>0$ (approaching), which is the sign convention of M2.1.

**Slow-time view.** Sampling the tone once per pulse, at $t = m\,T_{PRI}$, gives

$$
e^{j2\pi f_D\, m\, T_{PRI}}, \qquad m=0,1,\dots,63
$$

which is a complex sinusoid in the pulse index $m$ with phase step $\Delta\varphi = 2\pi f_D T_{PRI}$ per pulse. A sampled complex tone is unambiguous only if $\lvert\Delta\varphi\rvert<\pi$, i.e. $\lvert f_D\rvert < PRF/2$, which gives the $v_{\max}=\lambda\,PRF/4$ of M1.2.

**Plain-English meaning and tiny numerical example.**

| Target | $v$ | $f_D = 2v/\lambda$ | Phase step per pulse $2\pi f_D T_{PRI}$ | Cycles over the CPI $f_D\,T_{CPI}$ |
| ------ | --- | ------------------ | --------------------------------------- | ---------------------------------- |
| 1 | +15 m/s | +1000.0 Hz | $0.4\pi$ rad = 72.0 degrees | 12.8 |
| 2 | -8 m/s | -533.3 Hz | $-0.2133\pi$ rad = -38.4 degrees | -6.83 |
| 3 | +25 m/s | +1666.7 Hz | $0.6667\pi$ rad = 120.0 degrees | 21.3 |

**Sanity checks.**
- *Limiting cases:* $v=0$ gives no phase change; $v=v_{\max}=37.5$ m/s gives $f_D=2500$ Hz $=PRF/2$ and a phase step of exactly $2\pi(2500)(200\,\mu s)=\pi$, the edge of the unambiguous range. Agreed.
- *Second method (geometry):* if the target moves by $\lambda/2$ along the line of sight, the round-trip path changes by $\lambda$, which is exactly one full cycle of phase. At speed $v$ this takes $\lambda/(2v)$ seconds, so the phase repeats at the frequency $2v/\lambda$. This agrees with the derivation above. Agreed.
- *Simulation check:* for each $v \in \{-25,-8,0,15,25\}$ m/s the Doppler recovered from the slope of the unwrapped slow-time phase matches $2v/\lambda$ within 0.05 Hz (`test_recovered_doppler_equals_two_v_over_lambda`). For target 1 the script prints 1000.00 Hz recovered versus 1000.00 Hz theory. Agreed.
- *Sign and bin check:* $v=+9.375$ m/s gives $f_D=625$ Hz, which is exactly Doppler bin $8$ of a 64-point FFT ($PRF/64=78.125$ Hz per bin). The FFT of the slow-time samples peaks at bin 8, and $v=-9.375$ m/s peaks at bin 56, i.e. $-8$ (`test_doppler_phase_progression_matches_theory`, `test_negative_velocity_gives_negative_doppler_bin`). Agreed. This is a first look at the Doppler processing of M4.

**Key result.**

$$
\boxed{\,f_D=\frac{2v}{\lambda},\qquad \Delta\varphi_{\text{pulse}}=2\pi f_D\,T_{PRI}=\frac{4\pi v\,T_{PRI}}{\lambda}\,}
$$

---

## M2.4 The complete echo model

**Problem it solves.** Several targets are present at once, and each pulse produces several overlapping echoes. We need one formula, and a data layout that the receiver (M3, M4) can process.

**Terms.**
- *Superposition:* the received signal is the sum of the echoes of all targets, because the channel is linear.
- *Stream index* $q$: the sample number counted from the start of the first pulse; $q=m\,N_{PRI}+n$ for row $m$, column $n$, with $t_q=q/f_s$.

**Formula.** With targets $i=1,\dots,L$ and pulses $m'=0,\dots,63$:

$$
x[q] = \sum_{i=1}^{L}\sum_{m'=0}^{63}\ \alpha_i\;
s_0\!\left(t_q - m'T_{PRI} - \tau_{i,m'}\right)\;
e^{\,j2\pi f_{D,i}\,t_q} \;+\; w[q]
$$

where $s_0(u)=e^{j\pi k(u-T/2)^2}$ for $0\le u<T$ and $0$ otherwise (the M1 chirp, starting at $u=0$), $\tau_{i,m'}=2\left(R_i-v_i m'T_{PRI}\right)/c$, $f_{D,i}=2v_i/\lambda$, and $w[q]$ is the receiver noise of M2.6. The matrix is $X[m,n]=x[m\,N_{PRI}+n]$.

Two consequences of using the *stream* index:
1. An echo that starts near the end of one PRI simply continues into the next row (it is not cut off).
2. An echo that arrives after the next pulse has been sent lands in a later row, which reproduces range ambiguity automatically.

**Intra-pulse Doppler and coupling.** The factor $e^{j2\pi f_D t_q}$ also rotates the phase *inside* a pulse. For the fastest target ($f_D=1667$ Hz) the extra phase accumulated across one 10 us pulse is $2\pi(1667)(10^{-5}) = 0.105$ rad (6 degrees), which is small but kept in the model. A related effect, *range-Doppler coupling*, shifts the matched-filter peak of an LFM pulse by $f_D/k$ in time:

$$
\Delta\tau = \frac{f_D}{k} = \frac{1667}{2\times10^{12}} = 0.83\ \text{ns}
\quad\Rightarrow\quad
\Delta R = \frac{c\,\Delta\tau}{2} = 0.125\ \text{m}
$$

This is 1.7 % of a resolution cell, so it can be ignored for now; it is revisited when we measure range accuracy in M6.

**Plain-English meaning.** Row $m$ of $X$ is "what the radar heard during the PRI after pulse $m$". Each target appears as a block of 400 samples in the same fast-time position in every row, with a phase that rotates from row to row at its own Doppler rate. This is the structure the receiver will exploit.

**Sanity checks.**
- *Linearity:* the data for two targets equals the sum of the data for each target alone, to $10^{-12}$ (`test_echoes_add_linearly`). Agreed.
- *Waveform shape:* for a static target the echo samples equal the M1 chirp sample for sample (`test_echo_has_the_transmitted_waveform_shape`). Agreed.
- *Phase:* the first echo sample of a static target with $\phi=0.7$ has phase 0.7 rad (`test_reflection_phase_is_applied`). Agreed.
- *Chirp evaluation:* `lfm_pulse_at` at $u=n/f_s$ equals `lfm_chirp` (`test_lfm_pulse_at_matches_sampled_chirp`). Agreed.

**Key result.**

$$
\boxed{\,X[m,n]=\sum_i\ \alpha_i\, s_0\!\big(t_q-\text{(pulse start)}-\tau_i\big)\,e^{\,j2\pi f_{D,i}t_q}+w[m,n],\qquad X\in\mathbb{C}^{64\times 8000}\,}
$$

---

## M2.5 Attenuation: the radar equation

**Problem it solves.** The echoes of different targets are not equally strong. A distant target is much weaker than a close one, and this controls which targets can be detected.

**Terms.**
- *Transmit power* $P_t$: power radiated during the pulse (W).
- *Antenna gain* $G$: how much more power the antenna sends in the target direction than an isotropic antenna (linear number, not dB).
- *Radar cross-section* $\sigma$: the effective area (m$^2$) with which the target scatters power back; 1 m$^2$ is used here.
- *Effective aperture* $A_e = G\lambda^2/(4\pi)$: the area with which the antenna collects power.

**Derivation (step by step).**

1. The transmitter spreads power $P_t$ over a sphere of area $4\pi R^2$ with gain $G$. The power density at the target is
$$
S_1 = \frac{P_t\,G}{4\pi R^2}
$$
2. The target intercepts and re-radiates $\sigma S_1$ watts, as if it were an isotropic source. That power spreads over another sphere, so the density back at the radar is
$$
S_2 = \frac{\sigma\,S_1}{4\pi R^2} = \frac{P_t\,G\,\sigma}{(4\pi)^2R^4}
$$
3. The antenna collects $S_2$ over its effective aperture $A_e=G\lambda^2/(4\pi)$:
$$
P_r = S_2\,A_e = \frac{P_t\,G\,\sigma}{(4\pi)^2R^4}\cdot\frac{G\lambda^2}{4\pi}
$$

Simplifying:

$$
P_r = \frac{P_t\,G^2\,\lambda^2\,\sigma}{(4\pi)^3\,R^4}
$$

The factor $1/R^4$ is the *two-way* spreading loss (one $1/R^2$ on the way out, one on the way back). Since our pulse has $\lvert s\rvert=1$, the echo power per sample equals $\lvert\alpha\rvert^2$, so the amplitude is

$$
a = \sqrt{P_r}\ \propto\ \frac{1}{R^2}
$$

**Plain-English meaning and numerical example.** Illustrative parameters (not a design): $P_t=1$ kW, $G=30$ dB $=1000$, $\sigma=1$ m$^2$, $\lambda=0.03$ m. Then, for example at 5 km:

$$
P_r = \frac{10^{3}\cdot(10^{3})^2\cdot(0.03)^2\cdot 1}{(4\pi)^3\,(5000)^4}
= \frac{9\times10^{5}}{1984.4\times 6.25\times10^{14}}
= 7.26\times10^{-13}\ \text{W}
$$

| Target | Range | $R^4$ | Echo power $P_r$ |
| ------ | ----- | ----- | ---------------- |
| 1 | 2000 m | $1.6\times10^{13}$ | $2.83\times10^{-11}$ W |
| 2 | 5000 m | $6.25\times10^{14}$ | $7.26\times10^{-13}$ W |
| 3 | 8000 m | $4.10\times10^{15}$ | $1.11\times10^{-13}$ W |

**Sanity checks.**
- *Doubling the range:* $P_r$ drops by $2^4=16$, i.e. $10\log_{10}16 = 12.04$ dB (`test_radar_equation_follows_inverse_fourth_power`). Agreed.
- *Second method (amplitudes):* the amplitude ratio between 5 km and 2 km is $(2000/5000)^2=0.16$. Squaring it gives the power ratio $0.0256$, and $2.83\times10^{-11}\times 0.0256 = 7.26\times10^{-13}$ W, which matches the table (`test_amplitude_factor_is_two_way_inverse_square`). Agreed.
- *Value check:* the formula evaluated in code gives $7.2566\times10^{-13}$ W at 5 km (`test_radar_equation_value`). Agreed.

**Key result.**

$$
\boxed{\,P_r=\frac{P_t\,G^2\lambda^2\sigma}{(4\pi)^3R^4},\qquad a=\sqrt{P_r}\propto R^{-2},\qquad 12.04\ \text{dB loss per doubling of range}\,}
$$

---

## M2.6 Receiver noise and SNR

**Problem it solves.** Every real receiver adds noise, and the echoes are often weaker than the noise. We need a noise model that is realistic enough to predict detection performance, and a way to set the signal-to-noise ratio precisely.

**Terms.**
- *Thermal noise:* random voltage caused by the motion of electrons in the receiver, present at all temperatures above absolute zero.
- *Noise figure* $F$: how much extra noise the receiver adds compared with an ideal one (5 dB here, i.e. a factor 3.16).
- *AWGN:* additive white Gaussian noise. "White" means the same power at all frequencies in the band; "Gaussian" refers to its amplitude distribution.
- *Complex circular noise* $\mathcal{CN}(0,\sigma^2)$: noise whose real and imaginary parts are independent, zero-mean Gaussians with the same variance.
- *SNR:* the ratio of echo power to noise power, usually in dB.

**Formulas and derivation.**

*Noise power.* Thermal noise power in a bandwidth $B_n$ is

$$
P_n = k\,T_0\,B_n\,F
$$

with Boltzmann's constant $k=1.380649\times10^{-23}$ J/K and $T_0=290$ K. The noise is white over the whole sampled band, so $B_n=f_s=40$ MHz and $\sigma^2=P_n$.

*Statistics.* A large number of independent electron motions add up, so by the central limit theorem each of $I$ and $Q$ is Gaussian. Take $n=n_I+jn_Q$ with $n_I,n_Q\sim\mathcal{N}(0,\sigma^2/2)$ independent. Then

$$
E\lvert n\rvert^2 = E[n_I^2]+E[n_Q^2] = \frac{\sigma^2}{2}+\frac{\sigma^2}{2} = \sigma^2
$$

so the variance is split equally between $I$ and $Q$.

*Noise power is exponential.* Let $y=\lvert n\rvert^2 = n_I^2+n_Q^2$. The joint density of $(n_I,n_Q)$ is $\dfrac{1}{\pi\sigma^2}e^{-(n_I^2+n_Q^2)/\sigma^2}$. In polar coordinates ($r=\lvert n\rvert$, area element $r\,dr\,d\theta$), integrating over the angle $\theta\in[0,2\pi)$:

$$
p(r) = \frac{2r}{\sigma^2}\,e^{-r^2/\sigma^2} \quad\text{(Rayleigh)}
$$

Change variable to $y=r^2$, with $dy = 2r\,dr$:

$$
p(y) = \frac{p(r)}{2r} = \frac{1}{\sigma^2}\,e^{-y/\sigma^2}, \qquad y\ge0
$$

an exponential density with mean $\sigma^2$. Its tail is

$$
P(y>\gamma) = e^{-\gamma/\sigma^2}
$$

This tail is the false alarm probability of a simple threshold test and is used in M5: to get $P_{fa}=p$ we set $\gamma=\sigma^2\ln(1/p)$.

*Setting an SNR.* For an echo of amplitude $a$ the per-sample SNR and the noise power that gives a requested SNR are

$$
\text{SNR}=\frac{a^2}{\sigma^2}, \qquad
\sigma^2 = \frac{a^2}{10^{\,\text{SNR}_{dB}/10}}
$$

Remember: power ratios use $10\log_{10}$, amplitude ratios use $20\log_{10}$.

**Plain-English meaning and tiny numerical example.**
- Thermal floor: $kT_0=4.00\times10^{-21}$ W/Hz $= -174$ dBm/Hz.
- With $B_n=40$ MHz and $F=5$ dB: $\sigma^2 = 4.00\times10^{-21}\times 4\times10^{7}\times 3.162 = 5.06\times10^{-13}$ W $\approx -93$ dBm.
- Per-sample input SNR of the demo targets, $a^2/\sigma^2$:

| Target | Echo power | SNR per sample |
| ------ | ---------- | -------------- |
| 1 (2 km) | $2.83\times10^{-11}$ W | $+17.5$ dB |
| 2 (5 km) | $7.26\times10^{-13}$ W | $+1.6$ dB |
| 3 (8 km) | $1.11\times10^{-13}$ W | $-6.6$ dB |

Target 3 is *below* the noise in every single sample. That does not make it undetectable, as the next paragraph explains.

**Preview: why low per-sample SNR can still be detected.** Suppose the receiver correlates the $N=400$ samples of a pulse with the known pulse shape (a matched filter, derived in M3). With echo amplitude $a$ and $\lvert s[n]\rvert=1$, the signal adds coherently and the noise adds incoherently:

$$
\text{signal: } \Big\lvert\sum_{n=1}^{N} a\,s[n]\,s^*[n]\Big\rvert^2 = a^2N^2, \qquad
\text{noise power: } E\Big\lvert\sum_{n=1}^{N} w[n]\,s^*[n]\Big\rvert^2 = N\sigma^2
$$

$$
\text{SNR}_{out}=\frac{a^2N^2}{N\sigma^2}=N\cdot\text{SNR}_{in}
\quad\Rightarrow\quad 10\log_{10}400 = 26.0\ \text{dB gain}
$$

A second coherent sum over the 64 pulses (slow-time FFT, M4) adds another $10\log_{10}64=18.1$ dB. So target 3 can reach about $-6.6+26.0+18.1\approx 37.5$ dB after both steps. (If the receiver limited the noise to $B=20$ MHz, the per-sample SNR would be 3 dB better and the gain $BT=200$ is 3 dB smaller, giving the same final result.)

**Sanity checks** (1,000,000 noise samples, $\sigma^2=4$):
- Measured $E\lvert n\rvert^2$ is within 1 % of 4 (`test_noise_power_is_calibrated`). Agreed.
- Variances of $I$ and $Q$ are each within 1 % of $\sigma^2/2=2$; $E[n_In_Q]$, $E[n^2]$ and the mean are all about zero, which is the signature of circular symmetry (`test_noise_is_circularly_symmetric`). Agreed.
- $P(\lvert n\rvert^2>\sigma^2\ln(1/p))$ equals $p$ within 5 % for $p=0.1$ and $p=0.01$ (`test_noise_power_is_exponentially_distributed`). Agreed.
- A requested 10 dB SNR is measured within 0.05 dB of 10 dB on the simulated data (`test_requested_snr_is_achieved`). Agreed.
- Thermal floor is $-173.98$ dBm/Hz and noise figure adds directly in dB (`test_thermal_noise_floor_is_minus_174_dbm_per_hz`). Agreed.
- Second method for the noise level: $-174+10\log_{10}(4\times10^{7})+5 = -174+76.0+5 = -93.0$ dBm, matching $5.06\times10^{-13}$ W. Agreed.

**Key result.**

$$
\boxed{\,\sigma^2=kT_0f_sF,\qquad n\sim\mathcal{CN}(0,\sigma^2),\qquad \lvert n\rvert^2\sim\text{Exp}(\sigma^2),\qquad P(\lvert n\rvert^2>\gamma)=e^{-\gamma/\sigma^2}\,}
$$

---

## M2.7 Putting it together: the demonstration scenario

`configs/scenarios.py` provides two ready-made scenarios built on the same three targets of the project demonstration.

- `radar_equation_scenario(...)`: echo amplitudes come from the radar equation (M2.5) and the noise power from $kT_0f_sF$ (M2.6). This is the default used by the demo script.
- `snr_scenario(snr_db_per_target)`: the per-sample SNR of every target is chosen directly, with a noise power of 1 W. This is what the detection experiments of M5 will sweep.

`simulate_observation(cfg, targets, noise_power)` returns a `RadarObservation` holding the noise-free matrix, the noisy matrix, the targets and the noise power. The random generator is seeded from `cfg.seed`, so every run is reproducible.

Output of `scripts/run_channel_demo.py`:

```
noise power (kTB*F, B = fs, F = 5 dB): 5.065e-13 W
 range m   v m/s   f_D Hz  delay us  echo power W  SNR dB
    2000    15.0   1000.0     13.33     2.835e-11   17.48
    5000    -8.0   -533.3     33.33     7.257e-13    1.56
    8000    25.0   1666.7     53.33     1.107e-13   -6.60
data matrix: (64, 8000)
target 1: f_D from phase slope = 1000.00 Hz (theory 1000.00 Hz)
```

**Reading the figures.**
- In the noise-free pulse, each echo is a 10 us block, which on the range axis is $cT/2 = 1.5$ km wide: the uncompressed echo is smeared over 1.5 km. Pulse compression in M3 will shrink this to the 7.5 m of M1.3.
- The block heights follow the radar equation (17.5, 1.6 and $-6.6$ dB).
- In the noisy pulse the 2 km echo is obvious, the 5 km echo is only slightly visible, and the 8 km echo cannot be seen by eye. The receiver must find it using the processing gains of M2.6.
- In the data matrix every target is a vertical stripe: the same range in every row (no range migration), as predicted in M2.2.

## M2.8 Implementation

| Function / class | File | Purpose |
| ---------------- | ---- | ------- |
| `Target` | `target/target_model.py` | Point target: `range_m`, `velocity_mps`, `amplitude`, `phase_rad`, `alpha`, `range_at(t)`, `doppler_hz(lambda)` |
| `two_way_delay`, `delay_to_range` | `channel/propagation.py` | $\tau=2R/c$ and its inverse |
| `doppler_shift`, `doppler_to_velocity` | `channel/propagation.py` | $f_D=2v/\lambda$ and its inverse |
| `radar_equation_power` | `channel/propagation.py` | $P_r$ from the radar equation |
| `two_way_amplitude_factor` | `channel/propagation.py` | $(R_{ref}/R)^2$ amplitude law |
| `simulate_echoes` | `channel/propagation.py` | Noise-free $64\times8000$ matrix for any list of targets and any pulse function |
| `demodulate_target_echo` | `channel/propagation.py` | Per-pulse complex value for a known target, used to validate the Doppler model |
| `thermal_noise_power`, `snr_db`, `noise_power_for_snr` | `channel/noise.py` | $kT_0BF$, SNR in dB and the inverse |
| `complex_awgn`, `add_awgn` | `channel/noise.py` | Circular complex Gaussian noise (seeded) |
| `simulate_observation`, `RadarObservation` | `channel/simulator.py` | End-to-end clean and noisy observation |
| `radar_equation_scenario`, `snr_scenario` | `configs/scenarios.py` | Ready-made target sets |

Design choice: `simulate_echoes` takes the pulse as a function `pulse_fn(u)`, not as an array. This gives exact fractional delays and lets other waveforms (for example for the FMCW extension) be plugged in later without touching the channel code.

```bash
python scripts/run_channel_demo.py       # prints the scenario table, saves results/figures/m2_*.png
pytest                                   # 66 tests
```

## M2.9 Validation summary

| Test group | What it proves | Result |
| ---------- | -------------- | ------ |
| Target model (6 tests) | Complex $\alpha$, $R(t)=R_0-vt$, Doppler sign, input validation, immutability | Pass |
| Delay and Doppler relations | $\tau=2R/c$ and $f_D=2v/\lambda$ and their inverses; 15 m/s gives 1000 Hz | Pass |
| Echo position and shape | Static 3000 m target occupies samples 800 to 1199; waveform equals the M1 chirp; phase $\alpha$ applied; fractional delay keeps energy | Pass |
| Linearity | Two-target data is the sum of the single-target data ($10^{-12}$) | Pass |
| Doppler | Phase slope gives $2v/\lambda$ within 0.05 Hz for five velocities; FFT bin 8 for +9.375 m/s and bin 56 for -9.375 m/s; constant magnitude | Pass |
| Range migration | 0.32 m over the CPI, below 5 % of a resolution cell | Pass |
| Range ambiguity | 35 km target wraps to row 1 and 5 km apparent range | Pass |
| Attenuation | $R^{-4}$ law, 12.04 dB per doubling; value $7.2566\times10^{-13}$ W; amplitude law (0.16) consistent with the power law | Pass |
| Noise statistics | Power within 1 %; circular symmetry; exponential tail within 5 %; reproducible by seed | Pass |
| SNR calibration | Requested SNR achieved within 0.05 dB; thermal floor $-173.98$ dBm/Hz | Pass |
| Scenarios and observation | SNR order $17.5>1.6>-6.6$ dB with a 15.92 dB gap between 2 km and 5 km; reproducible observations | Pass |

All 66 tests pass (28 from Milestone 1 and 38 new).

## M2.10 Results

| | |
| --- | --- |
| <img src="results/figures/m2_received_pulse.png" alt="Received pulse, noise-free and noisy" width="100%"> | <img src="results/figures/m2_data_matrix.png" alt="Data matrix, noise-free and noisy" width="100%"> |
| **Received pulse.** Top: noise-free echoes at 2, 5 and 8 km, weaker with range. Bottom: the same pulse with noise, where the weakest echo is hidden. | **Data matrix** (pulse by range). Each target is a vertical stripe, the same range in every pulse. |
| <img src="results/figures/m2_slow_time_phase.png" alt="Slow-time phase of target 1" width="100%"> | <img src="results/figures/m2_noise_statistics.png" alt="Noise statistics" width="100%"> |
| **Doppler.** Target 1 phase rises linearly with pulse index with slope $2\pi f_D T_{PRI}$, $f_D=1000$ Hz. | **Noise.** Circular IQ cloud, and noise power following the exponential law $e^{-x}$. |
| <img src="results/figures/m2_loss_vs_range.png" alt="Two-way loss versus range" width="100%"> | |
| **Two-way loss.** Per-sample SNR from the radar equation: a straight line of $-12$ dB per doubling of range. | |

## M2.11 Summary table of key results

| Quantity | Formula | Value (demo) |
| -------- | ------- | ------------ |
| Round-trip delay | $\tau=2R/c$ | 13.33, 33.33, 53.33 us |
| Doppler frequency | $f_D=2v/\lambda$ | +1000, -533.3, +1666.7 Hz |
| Phase step per pulse | $2\pi f_DT_{PRI}$ | 72, -38.4, 120 degrees |
| Range change in one CPI | $v\,T_{CPI}$ | up to 0.32 m (4.3 % of a cell) |
| Echo power | $P_tG^2\lambda^2\sigma/((4\pi)^3R^4)$ | $2.83\times10^{-11}$, $7.26\times10^{-13}$, $1.11\times10^{-13}$ W |
| Loss with range | $R^{-4}$ | 12.04 dB per doubling |
| Noise power | $kT_0f_sF$ | $5.06\times10^{-13}$ W ($-93$ dBm) |
| Per-sample SNR | $a^2/\sigma^2$ | +17.5, +1.6, -6.6 dB |
| Matched-filter gain (preview) | $N=f_sT$ | 26.0 dB |
| Pulse integration gain (preview) | $10\log_{10}64$ | 18.1 dB |
| False alarm tail | $P(\lvert n\rvert^2>\gamma)=e^{-\gamma/\sigma^2}$ | $\gamma=\sigma^2\ln(1/P_{fa})$ |

## M2.12 Formula sheet

$$
R(t)=R_0-vt,\qquad \tau_m=\frac{2(R_0-vmT_{PRI})}{c},\qquad f_D=\frac{2v}{\lambda},\qquad \Delta\varphi=2\pi f_DT_{PRI}
$$

$$
x[q]=\sum_{i}\sum_{m'}\alpha_i\,s_0(t_q-m'T_{PRI}-\tau_{i,m'})\,e^{j2\pi f_{D,i}t_q}+w[q]
$$

$$
P_r=\frac{P_tG^2\lambda^2\sigma}{(4\pi)^3R^4},\qquad
\sigma^2=kT_0f_sF,\qquad
\text{SNR}=\frac{a^2}{\sigma^2},\qquad
p(\lvert n\rvert^2)=\frac{1}{\sigma^2}e^{-\lvert n\rvert^2/\sigma^2}
$$

## M2.13 Common mistakes and limitations

**Common mistakes**
- Using the wrong sign for velocity. In this project positive $v$ means approaching and gives positive Doppler.
- Forgetting the factor 2 in $f_D=2v/\lambda$ (round trip, again).
- Using $10\log_{10}$ for amplitude ratios or $20\log_{10}$ for power ratios.
- Splitting the noise power wrongly: for complex noise, each of $I$ and $Q$ has variance $\sigma^2/2$, not $\sigma^2$.
- Rounding the delay to a whole sample. At 25 ns per sample, that is 3.75 m of range error and a large phase error in the Doppler signal.
- Taking the range at $t=0$ for every pulse. For a moving target the delay changes from pulse to pulse.
- Comparing SNRs defined with different noise bandwidths ($f_s$ here versus $B$).

**Limitations of Milestone 2**
- Targets are non-fluctuating point scatterers with constant RCS and constant radial velocity.
- Stop-and-hop is assumed. Range change within a pulse is ignored apart from the Doppler phase; the Doppler time-scaling of the envelope ($2v/c\approx1.7\times10^{-7}$) is ignored.
- The receiver is not blanked during transmission, so a target inside the 1.5 km blind range (M1.2) would still appear in the simulated data. It is the user's job to keep targets outside it.
- Free-space propagation only: no atmospheric loss, multipath or antenna pattern.
- Noise is white and Gaussian. There is no clutter or interference yet (planned for M7), and no receiver filtering.

**Next: Milestone 3 (receiver and matched filtering).** We will derive the matched filter from the detection problem, implement pulse compression on this data, and check that echoes shrink from 1.5 km wide blocks to peaks about 7.5 m wide, located at the true ranges.

---

# Milestone 3 — Receiver and matched filtering

**Deliverable:** a working range-detection chain. The noisy data matrix from Milestone 2 is pulse-compressed with a matched filter, peaks are located to a fraction of a sample, and converted to range. Range resolution, SNR gain, noise statistics, Doppler tolerance and sidelobe control are validated against analytical results.

| Item | Value |
| ---- | ----- |
| Code | `src/radar/receiver/matched_filter.py`, `src/radar/receiver/range_processing.py`, `src/radar/visualization/receiver_plots.py` |
| Entry point | `scripts/run_receiver_demo.py` |
| Tests | `tests/test_matched_filter.py` (32 new tests; 98 in total, all passing) |
| Figures | `results/figures/m3_*.png` |

## M3.0 Learning roadmap

1. **The detection problem and why we correlate.** The likelihood ratio for "known echo in noise" tells us what the receiver should compute.
2. **The matched filter maximizes SNR.** A short Cauchy-Schwarz proof, and the gain it gives.
3. **Implementing it and reading its output.** Sliding correlation, where the peak lands, and how it becomes range.
4. **Pulse compression.** What the output looks like for an LFM echo (the autocorrelation of M1.8, now seen in the data).
5. **Noise at the filter output.** Power, distribution and correlation of the noise, and the threshold it implies.
6. **Range resolution and the delay estimate.** Mainlobe width, two-target separation, and sub-sample peak refinement.
7. **Doppler tolerance and range-Doppler coupling.** What happens when the target is moving.
8. **Sidelobes and windowing.** Why a strong target causes false peaks, and the cost of removing them.

The order follows the receiver's logic: first *what to compute* (1, 2), then *how* (3), then *what comes out for the signal* (4, 7), *for the noise* (5), and finally *how good the result is* (6) and *how to improve it* (8).

---

## M3.1 The detection problem and why we correlate

**Problem it solves.** After Milestone 2 the echo of a target is buried in noise and smeared over 400 samples. We need a rule that decides, as well as possible, whether an echo starting at a given sample is present. Rather than guess a rule, we derive it.

**Terms.**
- *Hypothesis* $H_0$: only noise is present. $H_1$: an echo is present.
- *Likelihood* $p(\mathbf{x}\mid H)$: the probability density of the received vector $\mathbf{x}$ if hypothesis $H$ is true.
- *Likelihood ratio* $\Lambda(\mathbf{x}) = p(\mathbf{x}\mid H_1)/p(\mathbf{x}\mid H_0)$: how much more likely the data is under $H_1$.
- *Sufficient statistic*: a function of the data that contains everything needed for the decision.

**Formula and derivation.** Take the $N=400$ received samples of one candidate echo position as a vector $\mathbf{x}$, and the transmitted pulse as the vector $\mathbf{s}$ (with $\lvert s[k]\rvert=1$). The two hypotheses are

$$
H_0:\ \mathbf{x}=\mathbf{w}, \qquad H_1:\ \mathbf{x}=a\,\mathbf{s}+\mathbf{w}, \qquad \mathbf{w}\sim\mathcal{CN}(\mathbf{0},\sigma^2\mathbf{I})
$$

with a known complex amplitude $a$. The density of complex Gaussian noise with variance $\sigma^2$ per sample is $\frac{1}{(\pi\sigma^2)^N}\exp\!\left(-\frac{\lVert\mathbf{u}\rVert^2}{\sigma^2}\right)$ for a vector $\mathbf{u}$. Under $H_1$ the noise is $\mathbf{u}=\mathbf{x}-a\mathbf{s}$, under $H_0$ it is $\mathbf{u}=\mathbf{x}$. So

$$
\Lambda(\mathbf{x}) = \exp\!\left(-\frac{\lVert\mathbf{x}-a\mathbf{s}\rVert^2}{\sigma^2}+\frac{\lVert\mathbf{x}\rVert^2}{\sigma^2}\right)
$$

Expand the norm: $\lVert\mathbf{x}-a\mathbf{s}\rVert^2 = \lVert\mathbf{x}\rVert^2 - 2\operatorname{Re}\{a^{*}\mathbf{s}^{H}\mathbf{x}\} + \lvert a\rvert^2\lVert\mathbf{s}\rVert^2$. The $\lVert\mathbf{x}\rVert^2$ terms cancel, leaving

$$
\ln\Lambda(\mathbf{x}) = \frac{2\operatorname{Re}\{a^{*}\,\mathbf{s}^{H}\mathbf{x}\}-\lvert a\rvert^2 N}{\sigma^2}
$$

The only data-dependent part is $\mathbf{s}^{H}\mathbf{x}=\sum_{k=0}^{N-1} x[k]\,s^{*}[k]$. The optimal test compares this correlation with a threshold, which is the Neyman-Pearson test of Milestone 5 for a known signal. When the phase of $a$ is unknown, as in a real radar, the natural statistic is the magnitude $\lvert\mathbf{s}^{H}\mathbf{x}\rvert^2$.

**Plain-English meaning and tiny example.** The best detector multiplies the received samples by the conjugate of the known pulse and adds them up. Where the data really contains $a\mathbf{s}$, every term $a\,s[k]s^{*}[k]=a$ adds in phase, so the sum is $aN$. Where there is only noise, the terms have random phases and the sum is much smaller. Tiny example with $N=4$, $s=[1,\,j,\,-1,\,-j]$, $a=1$ and no noise: $\mathbf{s}^{H}\mathbf{x}=1\cdot1+(-j)(j)+(-1)(-1)+(j)(-j)=1+1+1+1=4=N$.

**Sanity checks.**
- *Limiting case:* if $\mathbf{x}$ is orthogonal to $\mathbf{s}$ (for example a different code), $\mathbf{s}^{H}\mathbf{x}=0$ and the evidence for $H_1$ is zero. Agreed.
- *Second method:* the least-squares estimate of $a$ from $\mathbf{x}=a\mathbf{s}+\mathbf{w}$ is $\hat a=\mathbf{s}^{H}\mathbf{x}/\mathbf{s}^{H}\mathbf{s}=\mathbf{s}^{H}\mathbf{x}/N$, again the correlation divided by $N$. The test `test_peak_is_at_echo_start_and_equals_N_times_amplitude` shows the correlation equals $aN$ for $a=3$ (value 1200). Agreed.

**Key result.**

$$
\boxed{\,\ln\Lambda(\mathbf{x})=\frac{2\operatorname{Re}\{a^{*}\mathbf{s}^{H}\mathbf{x}\}-\lvert a\rvert^{2}N}{\sigma^{2}},\qquad \mathbf{s}^{H}\mathbf{x}=\sum_{k}x[k]\,s^{*}[k]\,}
$$

---

## M3.2 The matched filter maximizes SNR

**Problem it solves.** M3.1 assumed Gaussian noise and a known signal. We now ask a more general question: of all linear filters, which gives the best output SNR? The answer is the same filter, so the receiver does not depend on the Gaussian assumption to be a good choice.

**Terms.**
- *Linear filter:* output $z=\mathbf{h}^{H}\mathbf{x}$ for a weight vector $\mathbf{h}$.
- *Output SNR:* signal power at the output divided by noise power at the output.
- *Cauchy-Schwarz inequality:* for any two vectors, $\lvert\mathbf{h}^{H}\mathbf{s}\rvert^2\le\lVert\mathbf{h}\rVert^2\lVert\mathbf{s}\rVert^2$, with equality only if $\mathbf{h}$ is a scalar multiple of $\mathbf{s}$.

**Derivation.** Apply $\mathbf{h}$ to $\mathbf{x}=a\mathbf{s}+\mathbf{w}$:

$$
z = a\,\mathbf{h}^{H}\mathbf{s}+\mathbf{h}^{H}\mathbf{w}
$$

The signal part has power $\lvert a\rvert^2\lvert\mathbf{h}^{H}\mathbf{s}\rvert^2$. The noise part has power

$$
E\lvert\mathbf{h}^{H}\mathbf{w}\rvert^2=\mathbf{h}^{H}E[\mathbf{w}\mathbf{w}^{H}]\mathbf{h}=\sigma^2\,\mathbf{h}^{H}\mathbf{h}=\sigma^2\lVert\mathbf{h}\rVert^2
$$

So

$$
\text{SNR}_{out}=\frac{\lvert a\rvert^2\,\lvert\mathbf{h}^{H}\mathbf{s}\rvert^2}{\sigma^2\lVert\mathbf{h}\rVert^2}
\;\le\;\frac{\lvert a\rvert^2\,\lVert\mathbf{h}\rVert^2\lVert\mathbf{s}\rVert^2}{\sigma^2\lVert\mathbf{h}\rVert^2}
=\frac{\lvert a\rvert^2\lVert\mathbf{s}\rVert^2}{\sigma^2}
$$

where the inequality is Cauchy-Schwarz. Equality holds for $\mathbf{h}=\mathbf{s}$ (up to a scale). With $\lVert\mathbf{s}\rVert^2=N$ and the input SNR defined as $\text{SNR}_{in}=\lvert a\rvert^2/\sigma^2$:

$$
\text{SNR}_{out}=N\cdot\text{SNR}_{in}
$$

**Plain-English meaning and numerical example.** The matched filter collects all of the echo energy ($N$ samples, each with power $\lvert a\rvert^2$) into one number, while noise, which is random from sample to sample, grows only as $N$ and not as $N^2$. For us $N=400$, so

$$
G_{MF}=10\log_{10}400=26.02\ \text{dB}
$$

For the 8 km target, whose per-sample SNR is $-6.6$ dB, the output SNR is $-6.6+26.02=19.4$ dB.

**Sanity checks.**
- *Random filters:* 50 random complex filters of length 400 all give a gain at or below $N$, and $\mathbf{h}=\mathbf{s}$ gives exactly $N$ (`test_matched_filter_is_optimal_among_random_filters`). Agreed.
- *Simulation:* with an echo at $-5$ dB input SNR, the measured output SNR is $-5+26.02$ dB within 0.1 dB (`test_measured_snr_gain_on_simulated_data`). Agreed.
- *Consistency with M2.6:* the gain $N$ equals the "preview" gain derived there by coherent summation. Agreed.

**Key result.**

$$
\boxed{\,\mathbf{h}_{opt}=\mathbf{s},\qquad \text{SNR}_{out}=N\,\text{SNR}_{in},\qquad G_{MF}=10\log_{10}N=26.02\ \text{dB}\,}
$$

---

## M3.3 Implementation: sliding correlation and range

**Problem it solves.** The echo can start at any sample, so the correlation of M3.1 has to be computed for every possible start position $q$.

**Terms.**
- *FIR filter:* a filter whose output is a weighted sum of a finite number of input samples.
- *Taps:* the weights of the FIR filter.
- *Fast convolution:* computing a convolution through FFTs, which is much cheaper than summing directly for long signals.

**Formulas.** The sliding correlation is

$$
y[q]=\sum_{k=0}^{N-1}x[q+k]\,s^{*}[k]
$$

This is a convolution of $x$ with the FIR taps $h[j]=s^{*}[N-1-j]$ (the pulse **time-reversed and conjugated**), read out with a shift of $N-1$ samples. In code: `fftconvolve(x, taps)[N-1 : N-1+len(x)]`. With this alignment, $y[q]$ is the filter output for *an echo that starts at sample* $q$.

An echo with delay $\tau$ starts at sample $q=\tau f_s$, so a peak at sample $q$ means

$$
\tau=\frac{q}{f_s},\qquad R=\frac{c\,\tau}{2}=\frac{c\,q}{2f_s}=3.75\,q\ \text{m}
$$

The filter is applied to the whole data matrix flattened into one stream, not to each row separately. That way an echo which starts near the end of one PRI and continues into the next is compressed correctly.

**Plain-English meaning and tiny numerical example.** A static target at 3000 m has $\tau=20\ \mu s$, i.e. $q=800$. The compressed output has its peak at index 800 with value $N a$, and `range_axis(n, fs)[800]` returns 3000 m. The range grid spacing is $c/(2f_s)=3.75$ m, so without refinement the range error could be up to $\pm1.875$ m (see M3.6).

**Sanity checks.**
- Peak index 800 and amplitude $3.0\times400=1200$ for a target of amplitude 3 (`test_peak_is_at_echo_start_and_equals_N_times_amplitude`). Agreed.
- The phase of the peak equals the reflection phase 0.9 rad (`test_peak_phase_equals_reflection_phase`). Agreed.
- A target at 29,940 m has start sample 7984, so its echo crosses the row boundary at 8000. The compressed peak is still the full $N=400$ at row 0, index 7984 (`test_echo_straddling_two_rows_is_not_truncated`). Agreed.
- The taps equal the time-reversed conjugate of the pulse (`test_taps_are_time_reversed_conjugate_pulse`). Agreed.

**Key result.**

$$
\boxed{\,y[q]=\sum_{k=0}^{N-1}x[q+k]\,s^{*}[k],\qquad h[j]=s^{*}[N-1-j],\qquad R=\frac{c\,q}{2f_s}\,}
$$

---

## M3.4 Pulse compression

**Problem it solves.** In Milestone 1 we chose the chirp to get fine range resolution from a long pulse. Here we confirm that the matched filter delivers it on the simulated data.

**Terms.**
- *Pulse compression:* the narrowing of a long, modulated echo into a short, high peak by the matched filter.
- *Compressed pulse:* the filter output for one echo.
- *Mainlobe:* the central peak. *Sidelobes:* the lower peaks around it.

**Derivation.** For a single echo of amplitude $a$ starting at sample $q_0$, the filter output at $q=q_0+\ell$ is

$$
y[q_0+\ell]=a\sum_{k}s[k+\ell]\,s^{*}[k]\;=\;a\,R_s[\ell]
$$

which is $a$ times the autocorrelation of the pulse at lag $\ell$ (the noise-free case). The autocorrelation was derived in M1.8:

$$
\lvert R(\tau)\rvert=(T-\lvert\tau\rvert)\,\Big\lvert\operatorname{sinc}\!\big(k\tau(T-\lvert\tau\rvert)\big)\Big\rvert\approx T\,\lvert\operatorname{sinc}(B\tau)\rvert
$$

In samples, the peak is $\lvert R_s[0]\rvert=N$. Therefore:
- *Peak amplitude:* $aN$, so peak power $a^2N^2$.
- *Width:* about $1/B=50$ ns, which is 2 samples, instead of $T=10\ \mu s$ (400 samples).
- *Compression ratio:* $T/(1/B)=BT=200$ (the 400 samples at 2 samples per $1/B$ become $\approx 2$).

**Plain-English meaning.** The echo energy was spread over 400 samples at power $a^2$ each. After the filter, nearly all of it is in about 2 samples. The filter does not create energy: it re-arranges it in time so that it stands out above the noise.

**Numerical example (target at 3000 m, $a=1$).** The compressed samples next to the peak, normalized by $N$, are $[\,0.2121,\ 0.0050,\ 0.6366,\ 1.0000,\ 0.6366,\ 0.0050,\ 0.2121\,]$ at lags $-3$ to $+3$ samples. They equal $\lvert\operatorname{sinc}(B\tau)\rvert$ at $B\tau=1.5,\ 1,\ 0.5,\ 0,\dots$, i.e. $0.2122,\ 0,\ 0.6366,\ 1$.

**Sanity checks.**
- *Analytic shape:* over $\pm40$ samples, $\lvert y\rvert/N$ agrees with the formula to within 0.003 (`test_compressed_shape_matches_analytic_autocorrelation`), and the plot below shows the two curves on top of each other. Agreed.
- *First null and sidelobe:* the sample at lag 2 is below 0.02 and the first sidelobe at lag 3 is $-13.5$ dB (`test_first_null_at_one_over_B_and_peak_sidelobe_minus_13_dB`). Agreed.
- *Compression ratio:* 400 samples divided by 2 samples per $1/B$ gives 200 $=BT$ (`test_compression_ratio_is_time_bandwidth_product`). Agreed.

**Key result.**

$$
\boxed{\,y[q_0+\ell]=a\,R_s[\ell],\quad \text{peak}=aN,\quad \text{width}\approx\frac{1}{B}=50\ \text{ns},\quad \text{compression ratio}=BT=200\,}
$$

---

## M3.5 Noise at the matched-filter output

**Problem it solves.** To set a detection threshold we need the statistics of the output when there is no target.

**Terms.**
- *Output noise* $v[q]=\sum_k w[q+k]\,s^{*}[k]$: the filter applied to noise only.
- *Per-cell false alarm probability:* the chance that one range cell exceeds the threshold when only noise is present.

**Derivation.**

*Distribution.* $v[q]$ is a linear combination of complex Gaussian variables, so it is complex Gaussian with zero mean. It is circularly symmetric because $\mathbf{w}$ is.

*Power.* With $E[w[i]w^{*}[j]]=\sigma^2\delta_{ij}$:

$$
E\lvert v[q]\rvert^2=\sum_{k}\sum_{k'}E\big[w[q+k]\,w^{*}[q+k']\big]\,s^{*}[k]\,s[k']=\sigma^2\sum_k\lvert s[k]\rvert^2=N\sigma^2
$$

*Correlation between cells.* For a lag $\ell$:

$$
E\big[v[q+\ell]\,v^{*}[q]\big]=\sigma^2\sum_{k}s^{*}[k]\,s[k+\ell]\;\Rightarrow\;
\frac{E[v[q+\ell]v^{*}[q]]}{E\lvert v[q]\rvert^2}=\frac{R_s[\ell]}{N}\approx\operatorname{sinc}(B\ell/f_s)
$$

so neighbouring cells are correlated exactly like the pulse's own autocorrelation.

*Power law and threshold.* Because $v$ is circular complex Gaussian with variance $N\sigma^2$, the result of M2.6 applies: $\lvert v\rvert^2/(N\sigma^2)$ is exponential with mean 1, and

$$
P\big(\lvert v\rvert^2>\gamma\big)=\exp\!\left(-\frac{\gamma}{N\sigma^2}\right)
\;\Rightarrow\;
\gamma=N\sigma^2\ln\frac{1}{P_{fa}}
$$

**Plain-English meaning and numerical example.**
- For $P_{fa}=10^{-6}$ per cell: $\gamma=N\sigma^2\ln(10^{6})=13.82\,N\sigma^2$, which is 11.4 dB above the output noise power.
- Adjacent cells have correlation $\operatorname{sinc}(0.5)=2/\pi=0.637$, cells two apart have correlation 0, and three apart $-0.212$. Noise "peaks" therefore span about two cells, and cells are not independent, which matters for CFAR in M5.
- Compare the threshold with the demo: the threshold is 11.4 dB, while the weakest target (8 km) has about 17 to 19 dB after compression. It is clearly detected. A target whose output SNR were below about 11 dB (an input SNR below about $-15$ dB) would not be reliably detected by this simple threshold.

**Sanity checks** (512,000 simulated noise samples, $\sigma^2=2$):
- Measured output power is $0.998\,N\sigma^2$, within 1 % (`test_output_noise_power_is_N_sigma2`). Agreed.
- $P(\lvert v\rvert^2/N\sigma^2>\ln(1/p))$ equals $p$ within 10 % for $p=0.1$ and $0.01$ (`test_output_noise_power_is_exponential`). Agreed.
- Measured correlation at lags 1, 2, 3 is $0.6365,\ 0.0050,\ -0.2115$ against theory $0.6366,\ 0,\ -0.2122$ (`test_output_noise_correlation_follows_sinc`). Agreed.
- Noise-only data (seed 1) gives no peaks above the $10^{-6}$ threshold (`test_noise_only_gives_no_detections`). Agreed.

**Key result.**

$$
\boxed{\,v\sim\mathcal{CN}(0,N\sigma^2),\qquad \frac{E[v[q+\ell]v^{*}[q]]}{N\sigma^2}=\frac{R_s[\ell]}{N},\qquad \gamma=N\sigma^2\ln\frac{1}{P_{fa}}\,}
$$

---

## M3.6 Range resolution and the delay estimate

**Problem it solves.** We promised $\Delta R=c/(2B)=7.5$ m. We need to see what that means precisely, and how accurately the peak position (the delay) can be read.

**Terms.**
- *−3 dB width:* the width of the mainlobe at half power.
- *Rayleigh resolution:* the distance from the mainlobe peak to its first null, $1/B$ in delay.
- *Range grid:* the 3.75 m spacing of the output samples.
- *Band-limited interpolation:* reconstructing values between samples of a signal that has no frequency content above half the sampling rate.

**Resolution of a single compressed target.** From $\lvert\operatorname{sinc}(B\tau)\rvert^2=\tfrac12$ one gets $B\tau\approx0.443$, so the full $-3$ dB width is $2\times0.443/B=0.886/B$:

$$
\text{width}_{-3\,dB}=\frac{0.886}{B}\ \Rightarrow\ \frac{0.886\,c}{2B}=6.65\ \text{m},\qquad
\text{first null at }\pm\frac{c}{2B}=\pm7.5\ \text{m}
$$

Measured from the interpolated simulated output: $-3$ dB width $=6.56$ m (theory 6.65 m, within 1.3 %) and first null at 7.50 m.

**Two targets.** The compressed output of two equal targets is the sum of two shifted sinc-like peaks, with a relative phase $\Delta\phi$ between them. Whether the sum shows two peaks therefore depends on $\Delta\phi$ as well as on the separation. Results (peaks above $-6$ dB, and the dip between them relative to the lower peak):

| Separation | $\Delta\phi=0$ | $\Delta\phi=\pi/2$ | $\Delta\phi=\pi$ |
| ---------- | -------------- | ------------------ | ---------------- |
| 3.75 m ($0.5\,\Delta R$) | 1 peak | 1 peak | 2 peaks (dip $-45$ dB) |
| 7.5 m ($1\,\Delta R$) | 1 peak | 2 peaks (dip $-0.9$ dB) | 2 peaks (dip $-47$ dB) |
| 11.25 m ($1.5\,\Delta R$) | 2 peaks (dip $-2.3$ dB) | 2 peaks (dip $-7.6$ dB) | 2 peaks (dip $-51$ dB) |
| 15 m ($2\,\Delta R$) | 2 peaks (dip $-40$ dB) | 2 peaks (dip $-43$ dB) | 2 peaks (dip $-83$ dB) |

So $\Delta R=7.5$ m is the *nominal* resolution: two targets in quadrature are only just separated at that distance, in-phase targets merge, and **separation of at least $2\Delta R=15$ m is resolved for every relative phase** (tested for five phases with a dip below $-20$ dB). Closely spaced targets are studied further in M7.

**Locating the peak.** The grid spacing is 3.75 m, so the largest error of reading the peak sample is $\pm1.875$ m. Two refinements are implemented:
- *Parabolic:* a parabola through $\lvert y\rvert$ at the three samples around the peak. Simple, but biased because the peak is not a parabola.
- *FFT interpolation:* the compressed output has spectrum $\lvert S(f)\rvert^2$, which is zero outside $\pm B/2$, and it is sampled at $f_s=2B$. A band-limited signal sampled above the Nyquist rate can be reconstructed exactly, and zero-padding the FFT does exactly that. We upsample 32 times and then fit a parabola to the finely sampled magnitude.

For static targets at 3000, 3000.7, 3001.3 and 3002.9 m, the range errors are 0.000, 0.009, 0.011 and 0.007 m with FFT interpolation, versus up to 0.09 m with the parabola (`test_fft_refinement_recovers_fractional_range`). Both are far below the 3.75 m grid. These are noiseless errors; with noise the accuracy is limited by the CRLB, studied in M6.

**Sanity checks.**
- *Limiting case:* when the echo falls exactly on a sample, both methods return the integer index with zero error. Agreed.
- *Resolution tests:* 15 m separation is resolved for all phases; 3.75 m in phase merges; 7.5 m in quadrature gives a shallow dip between $-3$ and $0$ dB (`test_targets_2_resolution_cells_apart_are_resolved_for_any_phase`, `test_targets_closer_than_a_cell_merge_when_in_phase`, `test_targets_one_cell_apart_in_quadrature_are_just_resolved`). Agreed.
- *Width:* $-3$ dB width within 3 % of $0.886/B$ (`test_mainlobe_width_is_close_to_0p886_over_B`). Agreed.

**Key result.**

$$
\boxed{\,\text{width}_{-3\,dB}=\frac{0.886}{B}\ (6.65\ \text{m}),\qquad \text{first null}=\frac{1}{B}\ (7.5\ \text{m}),\qquad \text{resolved for any phase if } \Delta R_{sep}\ge2\,\frac{c}{2B}\,}
$$

---

## M3.7 Doppler tolerance and range-Doppler coupling

**Problem it solves.** The matched filter uses the *zero-Doppler* pulse, but real echoes of moving targets carry the Doppler factor $e^{j2\pi f_Dt}$ (M2.3). We need to know how much that mismatch costs.

**Terms.**
- *Ambiguity function* $\chi(\tau,f_D)$: the matched-filter response to an echo with delay offset $\tau$ and Doppler $f_D$.
- *Doppler tolerant:* a waveform whose matched-filter peak survives large Doppler shifts. LFM is such a waveform.

**Derivation.** Repeat the autocorrelation derivation of M1.8, but with the extra factor $e^{j2\pi f_Dt}$ in the echo:

$$
\chi(\tau,f_D)=\int s(t)\,s^{*}(t-\tau)\,e^{j2\pi f_Dt}\,dt
=e^{-j\pi k\tau^2}\int e^{\,j2\pi\,(k\tau+f_D)\,t}\,dt
$$

The only change from M1.8 is that $k\tau$ is replaced by $k\tau+f_D$ (the product $s\,s^{*}$ still collapses to a plain exponential). Integrating over the overlap of length $T-\lvert\tau\rvert$:

$$
\lvert\chi(\tau,f_D)\rvert=(T-\lvert\tau\rvert)\,\Big\lvert\operatorname{sinc}\!\big((k\tau+f_D)(T-\lvert\tau\rvert)\big)\Big\rvert
$$

*Peak.* The sinc argument is zero for $k\tau+f_D=0$, i.e.

$$
\tau_{peak}=-\frac{f_D}{k},\qquad \lvert\chi\rvert_{peak}=T-\frac{\lvert f_D\rvert}{k}\approx T
$$

So the peak keeps (almost) its full height and only moves in time. This is the *range-Doppler coupling* of M2.4.

*At the nominal delay $\tau=0$,* the response is $T\operatorname{sinc}(f_DT)$.

**Plain-English meaning and numerical example.** For the fastest target ($v=25$ m/s, $f_D=1667$ Hz):
- Amplitude at $\tau=0$: $\operatorname{sinc}(f_DT)=\operatorname{sinc}(0.0167)=0.99954$, a loss of 0.004 dB.
- Peak shift: $\tau_{peak}=-1667/(2\times10^{12})=-0.83$ ns, i.e. $-0.033$ samples or $-0.125$ m. Since $v>0$ means approaching, the echo appears very slightly *closer* than it is. For $v=-8$ m/s the shift is $+0.04$ m.
- The shift is 1.7 % of the 7.5 m resolution cell. It becomes a range bias that M6 can correct, because $f_D$ is measured by the Doppler processing of M4.

**Sanity checks.**
- Simulated peak amplitude for $v=25$ m/s is $0.99954\,N$, matching $\operatorname{sinc}(f_DT)$ to $10^{-4}$ (`test_doppler_costs_almost_nothing_for_lfm`). Agreed.
- The FFT-refined peak is at sample $799.967$, a shift of $-0.033$ samples, against the predicted $-f_Df_s/k=-0.0333$ (`test_range_doppler_coupling_shifts_the_peak_by_minus_fd_over_k`). Agreed. This is also a numerical confirmation of the coupling predicted in M2.4.
- *Limiting case:* $f_D=0$ gives back $T\operatorname{sinc}(k\tau T)$, the result of M1.8. Agreed.

**Key result.**

$$
\boxed{\,\lvert\chi(\tau,f_D)\rvert=(T-\lvert\tau\rvert)\Big\lvert\operatorname{sinc}\!\big((k\tau+f_D)(T-\lvert\tau\rvert)\big)\Big\rvert,\qquad \tau_{peak}=-\frac{f_D}{k}\,}
$$

---

## M3.8 Sidelobes and windowing

**Problem it solves.** The unweighted matched filter has sidelobes of $-13.3$ dB. A strong target's sidelobes can exceed the threshold and appear as false targets, or hide a weak target next to it.

**Terms.**
- *Peak sidelobe level (PSL):* the highest sidelobe relative to the peak, in dB.
- *Window* $w[k]$: a smooth weighting that tapers the filter ends.
- *Mismatched (weighted) filter:* a filter $c[k]=s^{*}[k]\,w[k]$ that is no longer exactly matched.
- *Mismatch loss:* the SNR lost by using a weighted instead of the matched filter.

**The problem in our data.** With the plain matched filter, the 2 km target reaches 43.5 dB above the noise. Its sidelobes start at $-13$ dB and fall slowly, and they stay above the 11.4 dB threshold (that is, within $43.5-11.4\approx32$ dB of the peak) out to roughly 110 m on either side of the target. Result for the three-target scenario: **26 peaks** cross the threshold, i.e. the 3 real ones plus 23 sidelobe peaks (22 around the 2 km target and 1 beside the 5 km target). This is the situation the middle panel of the pulse-compression figure shows.

**Derivation of the weighted filter.** Use taps $c[k]=s^{*}[k]\,w[k]$, so $y[q]=\sum_kx[q+k]\,s^{*}[k]\,w[k]$. For LFM there is a convenient fact: the instantaneous frequency is $f=k\,t$ (M1.4), so position inside the pulse maps one-to-one to frequency. Weighting the pulse in time therefore weights the filter's *spectrum*, which is the standard way to lower sidelobes of a band-limited response. The cost follows directly from the SNR derivation of M3.2, now with $\mathbf{h}=\mathbf{w}\odot\mathbf{s}$:

$$
\text{SNR}_{out}=\frac{\lvert a\rvert^2\,\big\lvert\sum_kw[k]\big\rvert^2}{\sigma^2\sum_kw^2[k]},\qquad
L=\frac{\big\lvert\sum_kw[k]\big\rvert^2}{N\sum_kw^2[k]}\ \ (\le1\ \text{by Cauchy-Schwarz})
$$

The peak amplitude becomes $a\sum_kw[k]$ and the output noise power $\sigma^2\sum_kw^2[k]$.

**Plain-English meaning and numerical example.** For a Hamming window on 400 samples (mean $\approx0.54$, mean square $\approx0.397$): $L=0.54^2/0.397=0.735$, i.e. $-1.35$ dB. Measured on the simulated 400-sample pulse:

| Filter | $-3$ dB width | First null | PSL | SNR loss |
| ------ | ------------- | ---------- | --- | -------- |
| Rectangular (matched) | 6.56 m | 7.5 m | $-13.3$ dB | 0 dB |
| Hamming | 9.38 m | 15.0 m | $-42.3$ dB | $-1.35$ dB |
| Hann | 10.78 m | 15.0 m | $-31.5$ dB | $-1.77$ dB |

Hamming lowers the sidelobes by 29 dB, costs 1.35 dB of SNR and widens the mainlobe by a factor 1.43 (the first null moves from 7.5 m to 15 m, which is the $2\Delta R$ of M3.6). With Hamming, the scenario produces exactly 3 peaks, at $1999.91$, $4999.96$ and $7999.55$ m: errors of $-0.09$, $-0.04$ and $-0.45$ m, with peak SNRs of $42.0$, $26.6$ and $17.4$ dB against the expected $42.1$, $26.2$ and $18.1$ dB (the difference is noise on the peak).

**Sanity checks.**
- Rectangular PSL is $-13.3$ dB and Hamming PSL is below $-40$ dB, with a mainlobe more than 1.3 times wider (`test_hamming_lowers_sidelobes_and_widens_mainlobe`). Agreed.
- The loss formula gives $-1.35$ dB, and the simulation (peak power over measured output noise power) gives the same within 0.05 dB (`test_window_snr_loss_matches_formula_and_simulation`). Agreed.
- Without a window, the scenario has more than 3 peaks; with Hamming it has exactly 3 and each is within 1.5 m of the truth (`test_strong_target_sidelobes_cause_extra_peaks_without_a_window`, `test_three_targets_found_with_hamming_window`). Agreed.

**Key result.**

$$
\boxed{\,c[k]=s^{*}[k]\,w[k],\qquad L=\frac{\big\lvert\sum_kw[k]\big\rvert^2}{N\sum_kw^2[k]},\qquad \text{Hamming: PSL}=-42\ \text{dB at a loss of }1.35\ \text{dB}\,}
$$

---

## M3.9 Putting it together

Output of `scripts/run_receiver_demo.py` for the three-target scenario of M2 (seed 0):

```
matched filter gain N = 400 (26.02 dB)

single compressed target: -3 dB width | first null | peak sidelobe | SNR loss
  None       6.56 m |   7.50 m |  -13.3 dB |  0.00 dB
  hamming    9.38 m |  15.00 m |  -42.3 dB | -1.35 dB
  hann      10.78 m |  15.00 m |  -31.5 dB | -1.77 dB

window = None: 26 peaks above the threshold (3 targets present)

window = hamming: 3 peaks above the threshold (3 targets present)
   true R m   est R m  error m  peak SNR dB  expected dB
     2000.0  1999.906   -0.094         42.0         42.1
     5000.0  4999.962   -0.038         26.6         26.2
     8000.0  7999.553   -0.447         17.4         18.1
```

**Reading the figures.**
- Before compression the 8 km echo cannot be seen. After compression it stands about 17 dB above the noise.
- The $-13$ dB sidelobes of the strong 2 km target form the "forest" of peaks in the rectangular plot; Hamming removes them.
- The errors of 0.04 to 0.45 m are far smaller than the 3.75 m grid and the 7.5 m resolution. The remaining differences come from noise: the weakest target has the largest error, as expected.

## M3.10 Implementation

| Function / class | File | Purpose |
| ---------------- | ---- | ------- |
| `matched_filter_taps(pulse, window)` | `receiver/matched_filter.py` | Time-reversed conjugate (optionally windowed) taps |
| `matched_filter(x, pulse, window)` | `receiver/matched_filter.py` | Sliding correlation of a 1-D stream by fast convolution |
| `pulse_compress(data, pulse, window)` | `receiver/matched_filter.py` | Compresses a whole data matrix as one stream |
| `peak_response`, `output_noise_gain`, `output_snr_gain`, `mismatch_loss_db` | `receiver/matched_filter.py` | Peak, noise gain, SNR gain and window loss for a filter |
| `range_axis(n, fs)` | `receiver/range_processing.py` | $R=cn/(2f_s)$ |
| `interpolate_fft`, `refine_peak_fft`, `refine_peak_parabolic` | `receiver/range_processing.py` | Sub-sample peak location |
| `power_threshold(noise_out, pfa)` | `receiver/range_processing.py` | $\gamma=N\sigma^2\ln(1/P_{fa})$ |
| `estimate_ranges(row, fs, noise_out, pfa)` | `receiver/range_processing.py` | Peaks above threshold, converted to `RangeEstimate` (index, delay, range, peak SNR) |

The threshold detector in `estimate_ranges` is deliberately the simplest possible one (fixed threshold, known noise power). Proper detection theory, ROC curves and CFAR are Milestone 5, and maximum-likelihood range estimation with its CRLB is Milestone 6.

```bash
python scripts/run_receiver_demo.py      # prints the table above, saves results/figures/m3_*.png
pytest                                   # 98 tests
```

## M3.11 Validation summary

| Test group | What it proves | Result |
| ---------- | -------------- | ------ |
| Filter definition and alignment | Taps are time-reversed conjugate; peak at index 800 with value $aN$; peak phase equals reflection phase; no truncation across rows | Pass |
| Pulse compression shape | $\lvert y\rvert/N$ equals the analytic autocorrelation (3e-3); first null at $1/B$; first sidelobe $-13.5$ dB; compression ratio $BT$ | Pass |
| SNR gain | $G=N$ (26.02 dB); measured gain within 0.1 dB; no random filter beats the matched filter | Pass |
| Output noise | Power $N\sigma^2$ (1 %); exponential law (10 %); correlation equals sinc (0.01) | Pass |
| Threshold | $\gamma=N\sigma^2\ln(1/P_{fa})$; noise-only gives no peaks | Pass |
| Doppler tolerance | Amplitude equals $\operatorname{sinc}(f_DT)$ (1e-4); peak shift equals $-f_D/k$ (0.01 sample) | Pass |
| Peak refinement | FFT interpolation within 0.05 m, parabola within 0.15 m for fractional ranges | Pass |
| Resolution | $2\Delta R$ resolved for five phases; merge below one cell in phase; marginal at one cell in quadrature | Pass |
| Windowing | Hamming PSL $<-40$ dB, mainlobe $>1.3\times$ wider; loss $-1.35$ dB by formula and by simulation | Pass |
| End to end | Hamming finds exactly 3 targets within 1.5 m; rectangular produces extra sidelobe peaks | Pass |

All 98 tests pass (66 from Milestones 1 and 2, and 32 new).

## M3.12 Results

| | |
| --- | --- |
| <img src="results/figures/m3_pulse_compression.png" alt="Raw echo, rectangular and Hamming compression" width="100%"> | <img src="results/figures/m3_mainlobe.png" alt="Compressed mainlobe against theory" width="100%"> |
| **Pulse compression.** Top: raw data. Middle: matched filter, with 26 threshold crossings from sidelobes. Bottom: Hamming, exactly three peaks. | **Mainlobe.** Simulated output on top of the analytic formula; green lines mark the $\pm7.5$ m first nulls. |
| <img src="results/figures/m3_resolution.png" alt="Two-target resolution" width="100%"> | <img src="results/figures/m3_windows.png" alt="Window comparison" width="100%"> |
| **Resolution.** Two equal targets for different separations and relative phases. | **Windows.** Rectangular, Hamming and Hann: sidelobe level against mainlobe width and SNR loss. |
| <img src="results/figures/m3_noise_after_mf.png" alt="Noise statistics after the matched filter" width="100%"> | |
| **Noise after the filter.** Exponential power law, and correlation between neighbouring cells following the sinc. | |

## M3.13 Summary table of key results

| Quantity | Formula | Value |
| -------- | ------- | ----- |
| Matched filter | $y[q]=\sum_kx[q+k]s^{*}[k]$ | peak at echo start sample |
| SNR gain | $N$ | 400 = 26.02 dB |
| Compressed peak | $aN$ | 400 for $a=1$ |
| Compressed width ($-3$ dB / first null) | $0.886/B$, $1/B$ | 6.65 m, 7.5 m |
| Compression ratio | $BT$ | 200 |
| Output noise power | $N\sigma^2$ | $400\sigma^2$ |
| Adjacent-cell noise correlation | $\operatorname{sinc}(0.5)$ | 0.637 |
| Threshold for $P_{fa}=10^{-6}$ | $N\sigma^2\ln(1/P_{fa})$ | 11.4 dB above output noise |
| Range grid | $c/(2f_s)$ | 3.75 m |
| Resolved for any phase | $2\,c/(2B)$ | 15 m |
| Doppler loss at 1667 Hz | $\operatorname{sinc}(f_DT)$ | 0.004 dB |
| Range-Doppler coupling | $-f_D/k$ | $-0.83$ ns = $-0.125$ m |
| Rectangular PSL | | $-13.3$ dB |
| Hamming (PSL, loss, null) | | $-42.3$ dB, $-1.35$ dB, 15 m |

## M3.14 Formula sheet

$$
\ln\Lambda=\frac{2\operatorname{Re}\{a^{*}\mathbf{s}^{H}\mathbf{x}\}-\lvert a\rvert^2N}{\sigma^2},\qquad
\mathbf{h}_{opt}=\mathbf{s},\qquad \text{SNR}_{out}=N\,\text{SNR}_{in}
$$

$$
y[q]=\sum_{k=0}^{N-1}x[q+k]\,s^{*}[k]\,w[k],\qquad h[j]=s^{*}[N-1-j]\,w[N-1-j],\qquad R=\frac{c\,q}{2f_s}
$$

$$
\lvert\chi(\tau,f_D)\rvert=(T-\lvert\tau\rvert)\,\Big\lvert\operatorname{sinc}\!\big((k\tau+f_D)(T-\lvert\tau\rvert)\big)\Big\rvert,\qquad \tau_{peak}=-\frac{f_D}{k}
$$

$$
E\lvert v\rvert^2=\sigma^2\sum_kw^2\lvert s\rvert^2,\qquad
\gamma=E\lvert v\rvert^2\ln\frac{1}{P_{fa}},\qquad
L=\frac{\lvert\sum_kw\rvert^2}{N\sum_kw^2}
$$

## M3.15 Common mistakes and limitations

**Common mistakes**
- Forgetting the conjugate on the reference pulse. Without it the signal terms do not add in phase and the gain is lost.
- Not time-reversing the taps when using `convolve` (correlation and convolution differ by a reversal).
- Off-by-$(N-1)$ alignment: the convolution output peaks $N-1$ samples after the echo start, so it must be shifted by $N-1$ to give the start sample (and hence the delay).
- Filtering each row separately, which truncates echoes that cross the row boundary.
- Using the threshold of the raw data (noise power $\sigma^2$) on the filter output, whose noise power is $N\sigma^2$.
- Treating $7.5$ m as a guaranteed resolution for all phases. It is nominal; $2\Delta R$ is the safe figure.
- Reading a "peak above threshold" next to a very strong target as a real target. It may be a sidelobe.
- Applying FFT interpolation to a row with a peak at its very edge (the row is treated as periodic).

**Limitations of Milestone 3**
- Only single-pulse compression. Combining the 64 pulses to measure velocity and gain another 18 dB is Milestone 4.
- The filter is matched to the zero-Doppler pulse. The loss is negligible for our velocities (0.004 dB), but it would grow for much higher Doppler.
- The threshold detector assumes the noise power is known, which is why it is a preview and not the final detector. CFAR (M5) removes this assumption.
- Neighbouring cells are correlated, so the per-cell $P_{fa}$ is not exactly the false-alarm rate per scan; M5 treats this properly.
- The Hamming window is one choice among many. Its 1.35 dB loss and wider mainlobe are a trade-off that depends on the application.
- Peak refinement is noiseless-accurate; with noise, accuracy is bounded by the CRLB (M6).

**Next: Milestone 4 (Doppler processing).** Using the pulse-compressed matrix, we will take an FFT across the 64 pulses in each range cell. This will produce the range-Doppler map, where each target appears as a peak at its range *and* velocity, with another 18 dB of gain.

---

# Milestone 4 — Doppler processing and the range-Doppler map

**Deliverable:** a working two-dimensional receiver. The pulse-compressed matrix of Milestone 3 is Fourier-transformed across the 64 pulses, giving a range-Doppler map in which every target is a peak at its range *and* radial velocity. Integration gain, Doppler resolution, velocity ambiguity, scalloping, windows and estimation accuracy are validated against analytical results.

| Item | Value |
| ---- | ----- |
| Code | `src/radar/receiver/doppler_processing.py`, `src/radar/visualization/doppler_plots.py` |
| Entry point | `scripts/run_doppler_demo.py` |
| Tests | `tests/test_doppler_processing.py` (13 new tests; 111 in total, all passing) |
| Figures | `results/figures/m4_*.png` |

## M4.0 Learning roadmap

1. **Slow-time signal.** What a single range cell looks like from pulse to pulse.
2. **The DFT as a Doppler matched-filter bank.** Why an FFT is the right detector and what gain it gives.
3. **Doppler resolution and unambiguous velocity.** Bin spacing, $v_{max}$, aliasing.
4. **Windowing and scalloping.** Sidelobes, loss, and the straddle loss between bins.
5. **The range-Doppler map and the gain budget.** The whole chain, step by step.
6. **Peak finding and estimation.** Two-dimensional peaks, refinement, range-Doppler coupling, range at mid-CPI.
7. **Dynamic range.** A limit that no amount of Doppler processing removes.

*Why this order.* Item 1 gives the signal, item 2 the optimal processor for it, item 3 its basic limits, and item 4 how to trade sidelobes against loss. Only then is the full map (5) meaningful, and estimation (6) and its limitation (7) need the map.

## M4.1 The slow-time signal

**Problem it solves.** After pulse compression each pulse gives one complex number per range cell. A target's velocity is hidden in how these numbers change from pulse to pulse. We need an exact model of that sequence.

**Terms.**
- *Slow time:* time measured in whole pulses, $t_m=mT_{PRI}$, $m=0,\dots,N_p-1$.
- *Fast time:* time inside a pulse (range). Pulse compression works in fast time, the Doppler FFT in slow time.
- *Range cell:* one column of the compressed matrix $y[m,q]$.
- $N_p=64$ pulses, $T_{PRI}=1/PRF=200\ \mu$s.

**Derivation.** From M2, the echo of pulse $m$ is $a\,s(t-\tau)\,e^{j2\pi f_D(t+mT_{PRI})}$. After the matched filter, a target in cell $q_0$ contributes (noise-free)

$$
y[m,q_0]=a\,N\,e^{j\phi_0}\,e^{j2\pi f_D mT_{PRI}},
$$

because the filter peak is $aN$ (M3.3), and $e^{j\phi_0}$ collects the fixed phase (reflection phase and $e^{j2\pi f_D t}$ within the pulse). Every pulse has the *same amplitude*; only the phase advances by

$$
\Delta\phi=2\pi f_D T_{PRI}\quad\text{per pulse.}
$$

So the slow-time sequence is a sampled complex exponential (a tone) with frequency $f_D$ and sampling rate $PRF$.

**Meaning and example.** $v=+9.375$ m/s gives $f_D=2v/\lambda=625$ Hz, so $\Delta\phi=2\pi\cdot625\cdot200\ \mu\text{s}=0.785$ rad $=45^\circ$ per pulse. After 8 pulses the phase has made one full turn.

**Sanity check.** *Assumption:* the target stays in the same range cell for the whole CPI. It moves $v\,N_pT_{PRI}=15\cdot12.8\text{ ms}=0.19$ m for $v=15$ m/s, i.e. 2.6 % of a cell, which is negligible. Agreed.

> **Key result:** $y[m,q_0]=aN\,e^{j\phi_0}e^{j2\pi f_DmT_{PRI}}$, a tone at $f_D$ sampled at the PRF.

## M4.2 The DFT as a Doppler matched-filter bank

**Problem it solves.** The samples in one cell are noisy. We want the optimal detector of a tone with unknown frequency, and we want to know how much SNR it gains.

**Terms.**
- *Coherent integration:* summing complex samples with the phase aligned, so signals add in amplitude and noise in power.
- *Bin $p$:* output $Z[p]$ of the DFT, matched to Doppler $f_p=p\,PRF/N_p$.
- $\sigma_y^2=N\sigma^2$: noise power per sample after the range filter (M3.4).

**Derivation.** For one *known* $f_D$ the optimal detector is again the matched filter (M3.2): correlate the data with the conjugate of the expected tone,

$$
Z(f)=\sum_{m=0}^{N_p-1}y[m]\,e^{-j2\pi f mT_{PRI}}.
$$

The frequency is unknown, so we try a set of frequencies, one filter per hypothesis. Choosing $f_p=p/(N_pT_{PRI})$ gives exactly the DFT,

$$
Z[p]=\sum_{m=0}^{N_p-1}y[m]\,e^{-j2\pi pm/N_p},
$$

so *the DFT is a bank of $N_p$ matched filters*, and the FFT computes the whole bank cheaply. These tones are orthogonal, so the filters do not interfere.

*Gain.* If the target tone is exactly at bin $p_0$, put $y[m]=A\,e^{j2\pi p_0m/N_p}+n[m]$ with $A=aN$:

$$
Z[p_0]=A\sum_{m}1+\sum_m n[m]=N_pA+\sum_mn[m].
$$

Signal power $=N_p^2|A|^2$. The noise terms are independent, so noise power $=N_p\sigma_y^2$. Hence

$$
\text{SNR}_{out}=\frac{N_p^2|A|^2}{N_p\sigma_y^2}=N_p\,\frac{|A|^2}{\sigma_y^2},\qquad G_{Doppler}=N_p=64\ \ (18.06\ \text{dB}).
$$

Together with the range filter ($N=400$, 26.02 dB) the total is $G=N\,N_p=25600$, **44.08 dB**.

**Meaning and example.** With 64 pulses we can detect a target 18 dB weaker than in a single pulse. A target at $-16$ dB per sample has only 8.7 dB after the Hamming matched filter, which is *below* the 12.1 dB threshold ($P_{fa}=10^{-7}$), so one pulse cannot see it. After the Doppler FFT it has 24.6 dB, well above the threshold.

**Sanity check.** *Second method:* the noise-only map power is $\sigma^2\sum|c|^2\sum w^2$ (`rd_noise_power`). The test generates 64×8000 noise samples and the mean map power agrees with the prediction within 2 %, for rectangular and Hamming windows. The exceedance probability of $3\sigma^2$ equals $e^{-3}$ within 5 %. Agreed. The measured peaks of the demo agree with the prediction to within 0.7 dB (see M4.7, the demo table).

> **Key result:** $Z[p]=\sum_my[m]e^{-j2\pi pm/N_p}$ is a bank of $N_p$ matched filters. $G_{Doppler}=N_p$; total $=NN_p=44.08$ dB.

## M4.3 Doppler resolution and unambiguous velocity

**Problem it solves.** How close can two velocities be and still be told apart, and what is the largest velocity we can measure?

**Terms.**
- *Bin spacing* $\Delta f=PRF/N_p$.
- *Velocity aliasing:* a Doppler frequency outside $[-PRF/2,PRF/2)$ is indistinguishable from one inside, because slow time is sampled at the PRF.

**Derivation.** The DFT has $N_p$ bins over the sampling rate $PRF$:

$$
\Delta f=\frac{PRF}{N_p}=\frac{1}{N_pT_{PRI}}=\frac1{T_{CPI}},\qquad
\Delta v=\frac{\lambda}{2}\Delta f=\frac{\lambda}{2T_{CPI}}.
$$

With $\lambda=3$ cm, $T_{CPI}=12.8$ ms: $\Delta f=78.125$ Hz and $\Delta v=1.172$ m/s. Resolution is the inverse of the observation time, exactly as range resolution is the inverse of the bandwidth.

*Aliasing.* Pulse $m$ only samples the tone at $mT_{PRI}$. Frequencies $f_D$ and $f_D+k\,PRF$ give identical samples, because $e^{j2\pi kPRF\,mT_{PRI}}=e^{j2\pi km}=1$. So only $f_D\in[-PRF/2,PRF/2)$ is unambiguous:

$$
|v|<v_{max}=\frac{\lambda\,PRF}{4}=37.5\ \text{m/s},\qquad v_{app}=\big((v+v_{max})\bmod 2v_{max}\big)-v_{max}.
$$

(The apparent velocity repeats every $2v_{max}=75$ m/s.)

**Meaning and example.** A target at $+50$ m/s appears at $-25$ m/s, since $50-75=-25$; one at $+75$ m/s appears as stationary. A fast target can therefore look like a slow, receding one. A higher PRF widens $v_{max}$ but lowers the unambiguous range $R_{max}=c/(2PRF)$; this trade-off is the range-Doppler dilemma.

**Sanity check.** The test simulates $+50,\,75,\,-50$ m/s and reads $-25,\,0,\,+25$ m/s from the refined Doppler. Agreed (`test_velocity_aliasing`, figure below). *Two-target test:* two equal targets in one range cell are resolved for every relative phase at a separation of $2$ bins (2.34 m/s), as for range in M3. At 1 bin the result depends on the phase: in phase there is a clear null between them, in anti-phase they merge into one peak.

> **Key result:** $\Delta v=\lambda/(2T_{CPI})=1.172$ m/s; $v_{max}=\lambda PRF/4=37.5$ m/s; velocities repeat every 75 m/s. Use $2\Delta v$ as the safe resolution.

## M4.4 Windowing and scalloping

**Problem it solves.** A tone that is not exactly on a bin leaks into all bins, and a strong target's leakage can hide weak ones. A target between bins is also measured too weak (*scalloping*).

**Terms.**
- *Dirichlet kernel:* the DFT response of a rectangular window.
- *Scalloping loss:* the drop in peak amplitude for a tone halfway between bins.
- *Slow-time window* $w[m]$: weights applied across the pulses before the FFT.

**Derivation.** For a tone at $f=(p_0+\delta)\,\Delta f$ with $\delta\in[-\tfrac12,\tfrac12]$ bins, the rectangular-window bin amplitude at $p_0$ is

$$
|Z|=\Big|\sum_{m=0}^{N_p-1}e^{j2\pi\delta m/N_p}\Big|=\Big|\frac{\sin(\pi\delta)}{\sin(\pi\delta/N_p)}\Big|\approx N_p\,|\text{sinc}(\delta)|.
$$

At $\delta=\tfrac12$: $\text{sinc}(\tfrac12)=2/\pi=0.637$, i.e. $-3.92$ dB. At $\delta=\tfrac14$: $-0.91$ dB. With a window the numerator becomes $\sum w[m]e^{j2\pi\delta m/N_p}$. A window lowers the sidelobes (the first rectangular sidelobe is $-13.3$ dB) but widens the mainlobe, and costs SNR in the same way as in M3.8:

$$
G_w=\frac{|\sum_mw[m]|^2}{\sum_mw^2[m]},\qquad L_w=\frac{G_w}{N_p}.
$$

| Window | Loss $L_w$ | Scalloping at $\delta=\tfrac14$ | Scalloping at $\delta=\tfrac12$ |
| ------ | ---------- | ------- | ------- |
| Rectangular | 0 dB | $-0.91$ dB | $-3.92$ dB |
| Hamming | $-1.39$ dB | $-0.42$ dB | $-1.72$ dB |
| Hann | $-1.83$ dB | not computed | $-1.38$ dB |
| Chebyshev 70 dB | $-2.18$ dB | $-0.3$ dB | $-1.2$ dB |

**Meaning and example.** A window makes the response flatter across the bin, so the scalloping loss falls, but the whole peak is lower by $L_w$. The Hamming peak is $1.39$ dB lower at a bin centre, but it varies much less across the bin ($-1.72$ dB at half a bin against $-3.92$ dB), and its sidelobes are far lower.

**Sanity check.** Formula against simulation: the rectangular scalloping at $0.25$ and $0.5$ bin from simulated data agrees with $-0.91$ and $-3.92$ dB within 0.15 dB (`test_scalloping_rect`). The window losses of the table equal the computed $|\sum w|^2/(N_p\sum w^2)$ (`test_window_gains_match_formulas`). The scalloping figure shows simulation and $\text{sinc}(\delta)$ on top of each other. Agreed.

> **Key result:** rectangular scalloping $=\text{sinc}(\delta)$ ($-3.92$ dB at the worst point); window loss $L_w=|\sum w|^2/(N_p\sum w^2)$.

## M4.5 The range-Doppler map and the gain budget

**Problem it solves.** We need one function that goes from the data matrix to a map, and an accounting of what each step does to the noise and the target.

**Terms.**
- *Range-Doppler map:* $RD[p,q]=\sum_m w_D[m]\,y[m,q]\,e^{-j2\pi pm/N_p}$, with Doppler on one axis and range on the other.
- *Cell:* one $(p,q)$ position. Neighbouring cells are correlated.

**Algorithm.**
1. Pulse-compress the complete data matrix (M3) with range window $w_R$ to get $y[m,q]$.
2. Multiply each column by the Doppler window $w_D[m]$.
3. FFT along the pulses (slow time) and `fftshift`, so that bin $N_p/2$ is zero Doppler.
4. Axes: $R_q=c\,q/(2f_s)$ and $v_p=\tfrac{\lambda}{2}(p-N_p/2)PRF/N_p$.

**Derivation of the levels.** For a target at an exact bin centre and range sample, using M3 and M4.2 with windows:

$$
P_{peak}=|a|^2\Big|\sum_kw_R[k]\Big|^2\Big|\sum_mw_D[m]\Big|^2,\qquad
P_{noise}=\sigma^2\sum_kw_R^2[k]\sum_mw_D^2[m],
$$

and the detection threshold for a false-alarm probability $P_{fa}$ per cell, from the exponential law of $|RD|^2$ (M3.4), is $\gamma=P_{noise}\ln(1/P_{fa})$.

**Gain budget (weak-target demo, Hamming/Hamming).**

| Stage | Target 1 | Target 2 | Target 3 |
| ----- | -------- | -------- | -------- |
| Input SNR per sample | $-16$ dB | $-20$ dB | $-24$ dB |
| After range filter | 8.7 dB | 4.7 dB | 0.7 dB |
| After Doppler FFT | 24.6 dB | 21.4 dB | 16.7 dB |
| Expected (formula) | 25.3 dB | 21.3 dB | 17.3 dB |
| Threshold ($P_{fa}=10^{-7}$) | 12.1 dB | 12.1 dB | 12.1 dB |

Here the SNR in the range-filter row refers to the matched-filter output power divided by its own noise power, and in the Doppler row it is $|RD|^2/P_{noise}$ of the map. Both are measured against the noise at the same stage, so the threshold is the same at each stage: $\ln(10^7)=16.1$, i.e. $12.1$ dB.

**Sanity check.** The measured peak SNR of the three targets is within $0.7$ dB of the formula. The deviation is expected: a target is not exactly at a bin centre (up to 0.4 dB scalloping with a Hamming window), and the measurement contains noise. Agreed.

> **Key result:** $P_{peak}=|a|^2|\sum w_R|^2|\sum w_D|^2$; $P_{noise}=\sigma^2\sum w_R^2\sum w_D^2$; threshold $P_{noise}\ln(1/P_{fa})$.

## M4.6 Peak finding and estimation

**Problem it solves.** The map has peaks that are large compared to their neighbours. We must find them and convert their position into range and velocity with better accuracy than the grid (7.5 m and 1.17 m/s).

**Terms.**
- *Local maximum:* a cell above all 8 neighbours in a $3\times3$ block; the Doppler axis wraps around, because it is periodic.
- *Refinement:* location of the peak between grid points.

**Algorithm.** (1) Keep cells above $\gamma$ that are local maxima. (2) Doppler: zero-pad the slow-time vector of the peak's range cell to 4096 points and fit a parabola around the maximum. (3) Range: band-limited FFT interpolation along the peak's Doppler row (M3.7). (4) Correct the range-Doppler coupling of the LFM chirp.

**Coupling correction.** From M3.7, the compressed peak is displaced by $\Delta\tau=-f_D/k$. Adding $f_D/k$ back gives the delay. It is $1.67\cdot10^{3}/2\cdot10^{12}=0.83$ ns $=0.125$ m at $25$ m/s, and the measured $f_D$ from step 2 provides the correction:

$$
\hat\tau=\hat q/f_s+\hat f_D/k,\qquad\hat R=c\hat\tau/2,\qquad\hat v=\tfrac{\lambda}{2}\hat f_D.
$$

**The range refers to the middle of the CPI.** The Doppler FFT focuses on the target's mean position over $T_{CPI}$, not its position at pulse 0. An approaching target moves $v\,(N_p-1)T_{PRI}/2$ closer by the middle of the CPI, e.g. $0.126$ m for $v=20$ m/s. So the estimate is compared with $R_0-v(N_p-1)T_{PRI}/2$. This is a feature of the physics, not an error.

**Sanity check.** Noise-free target at 4000 m, 20 m/s: the estimated range and velocity are $3999.874$ m and $19.99998$ m/s, within 0.02 m of the mid-CPI range (`test_estimates_noiseless_with_coupling_correction`). The correction moves the estimate by exactly $0.1$ m ($f_D/k$) towards the true value. Agreed. With noise (57 Monte Carlo runs of the weak scenario, all three targets found) the RMS errors against the mid-CPI range are:

| Target | SNR after FFT | RMS range error | RMS velocity error |
| ------ | ------------- | --------------- | ------------------ |
| 1 | 24.6 dB | 0.18 m | 0.030 m/s |
| 2 | 21.4 dB | 0.34 m | 0.047 m/s |
| 3 | 16.7 dB | 0.45 m | 0.078 m/s |

The biases are all below $0.07$ m. The errors grow as the SNR drops, as the theory in Milestone 6 (the CRLB) predicts. A single run, such as the demo's, therefore shows range errors of 0.1 to 0.2 m, which is a noise effect and not a bug.

> **Key result:** $\hat R=\tfrac c2(\hat q/f_s+\hat f_D/k)$ refers to the middle of the CPI; $\hat v=\tfrac\lambda2\hat f_D$. Accuracy is a small fraction of a cell, limited by noise.

## M4.7 Dynamic range

**Problem it solves.** In the radar-equation scenario the 2 km target is far stronger than the others, as in a real scene. What does the map show?

**Terms.** *Dynamic range:* the ratio between the strongest signal that can be processed and the weakest one that can be detected next to it.

**What we observe.** The 2 km target reaches about 57–62 dB above the noise in the map, but the waveform's own sidelobes limit the useful range to about 45–50 dB. The sidelobe leakage of that one target extends over its range row and its Doppler column. The number of cells above the threshold, with 3 real targets:

| Range window / Doppler window | Peaks above threshold |
| ----------------------------- | --------------------- |
| Rectangular / rectangular | 169 |
| Hamming / Hamming | 32 |
| Chebyshev 70 / Chebyshev 70 | 6 (3 real + 3 sidelobes in the strong target's row) |

**Why.** Each window reduces the leakage, but the sidelobes of the strong target are still above the threshold, because the threshold is only 12 dB above the noise and the strong peak is almost 60 dB. Only a window that drops the sidelobes below the noise would give exactly 3 peaks. A better window costs SNR ($L_w$) and resolution. This is a trade-off that cannot be avoided, and it is the reason why real radars design the waveform and window together.

**Consequence for the demo.** The main demo uses the weak-target scenario, where no target is strong enough to create sidelobes above the threshold, so the integration gain is shown clearly. The radar-equation scenario is kept in the figure below for the comparison of windows.

> **Key result:** processing gain does not remove sidelobes. A strong target's leakage (about 57–62 dB here) can exceed the detection threshold in its row and column; windows reduce it at the cost of SNR and resolution.

## M4.8 Implementation

| Function / class | File | Purpose |
| ---------------- | ---- | ------- |
| `slow_time_weights`, `doppler_peak_gain`, `doppler_noise_gain`, `doppler_snr_gain`, `doppler_mismatch_loss_db` | `receiver/doppler_processing.py` | Window and its $\sum w$, $\sum w^2$, $G_w$, $L_w$ |
| `doppler_fft(compressed, window, nfft)` | `receiver/doppler_processing.py` | FFT across pulses, shifted so that zero Doppler is in the middle |
| `doppler_axis_hz`, `velocity_axis` | `receiver/doppler_processing.py` | $(p-N/2)PRF/N$ and $\lambda f/2$ |
| `range_doppler_map(data, pulse, range_window, doppler_window)` | `receiver/doppler_processing.py` | Complete chain; returns the map and the compressed matrix |
| `rd_noise_power`, `rd_peak_power` | `receiver/doppler_processing.py` | Analytic noise and peak levels of the map |
| `find_rd_peaks(rd, noise, pfa)` | `receiver/doppler_processing.py` | Threshold plus $3\times3$ local maximum, Doppler axis wrapped |
| `refine_doppler(z, prf, window, nfft, f_guess)` | `receiver/doppler_processing.py` | Zero-padded FFT plus parabola, result wrapped to $[-PRF/2,PRF/2)$ |
| `estimate_targets(...)` | `receiver/doppler_processing.py` | Range and velocity of each peak, with coupling correction |

Window names are the `scipy.signal.windows` names (symmetric), or a tuple such as `("chebwin", 70)`, or an array. (This milestone also made `pulse_compress` accept tuples.) The threshold detector is still the fixed-threshold preview; CFAR and ROC curves are Milestone 5.

```bash
python scripts/run_doppler_demo.py       # prints the tables above, saves results/figures/m4_*.png
pytest                                   # 111 tests
```

## M4.9 Validation summary

| Test group | What it proves | Result |
| ---------- | -------------- | ------ |
| Axes | Bin spacing $PRF/N_p$; $\Delta v=1.172$ m/s; zero Doppler in the middle | Pass |
| Window figures | $G_w$, $L_w$ equal the formulas: $-1.39$, $-1.83$, $-2.18$ dB | Pass |
| Peak at bin centre | $v=8\Delta v$ gives bin $N_p/2+8$, range index 800, $\lvert RD\rvert=NN_p$ | Pass |
| Scalloping | $-0.91$ dB and $-3.92$ dB at 0.25 and 0.5 bin (0.15 dB) | Pass |
| Aliasing | $50\to-25$, $75\to0$, $-50\to+25$ m/s | Pass |
| Doppler accuracy | Noise-free refinement within 0.02 m/s | Pass |
| Resolution | Two targets 2 bins apart resolved for four phases | Pass |
| Noise in the map | Mean power equals $\sigma^2\sum c^2\sum w^2$ (2 %); exponential tail (5 %) | Pass |
| False alarms | Noise only gives no peaks at $P_{fa}=10^{-7}$ | Pass |
| Integration gain | Weak targets are below the threshold after the range filter and found after the Doppler FFT | Pass |
| Estimation | Noise-free: mid-CPI range within 0.02 m; coupling correction equals $f_D/k=0.1$ m | Pass |
| Input checks | Invalid $P_{fa}$ is rejected | Pass |

All 111 tests pass (98 from Milestones 1 to 3, and 13 new).

## M4.10 Results

| | |
| --- | --- |
| <img src="results/figures/m4_range_doppler_map.png" alt="Range-Doppler map of three weak targets" width="100%"> | <img src="results/figures/m4_gain_cascade.png" alt="SNR after each processing stage" width="100%"> |
| **Range-Doppler map.** Targets 16–24 dB below the noise per sample, three detections (red crosses) at the true positions (circles). | **Gain cascade.** Input, after the range filter (below the threshold), after the Doppler FFT (above it). |
| <img src="results/figures/m4_doppler_windows.png" alt="Doppler spectrum for different windows" width="100%"> | <img src="results/figures/m4_scalloping.png" alt="Scalloping loss" width="100%"> |
| **Windows.** Doppler sidelobes against mainlobe width for a target at exactly bin 8. | **Scalloping.** Simulation on top of $\text{sinc}(\delta)$ for the rectangular window; Hamming and Hann are flatter. |
| <img src="results/figures/m4_doppler_resolution.png" alt="Doppler resolution of two targets" width="100%"> | <img src="results/figures/m4_velocity_ambiguity.png" alt="Velocity ambiguity" width="100%"> |
| **Resolution.** Two equal targets 0.5 to 2 bins apart, three relative phases. | **Ambiguity.** Apparent against true velocity; it repeats every 75 m/s. |
| <img src="results/figures/m4_window_comparison.png" alt="Window comparison on the radar-equation scenario" width="100%"> | |
| **Dynamic range.** The radar-equation scenario with three window pairs: 169, 32 and 6 peaks above the threshold. | |

## M4.11 Summary table of key results

| Quantity | Formula | Value |
| -------- | ------- | ----- |
| Slow-time signal | $aN\,e^{j2\pi f_DmT_{PRI}}$ | tone at $f_D$ |
| Integration gain | $N_p$ | 64 (18.06 dB) |
| Total gain, rect/rect | $NN_p$ | 25600 (44.08 dB) |
| Doppler bin | $PRF/N_p$ | 78.125 Hz |
| Velocity resolution | $\lambda/(2T_{CPI})$ | 1.172 m/s |
| Unambiguous velocity | $\lambda PRF/4$ | $\pm37.5$ m/s (repeats every 75 m/s) |
| Rect scalloping | $\text{sinc}(\delta)$ | $-3.92$ dB at half a bin |
| Hamming loss (slow time) | $\lvert\sum w\rvert^2/(N_p\sum w^2)$ | $-1.39$ dB |
| Map noise power | $\sigma^2\sum w_R^2\sum w_D^2$ | |
| Coupling correction | $f_D/k$ | 0.125 m at 25 m/s |

## M4.12 Formula sheet

$$
y[m,q_0]=aN\,e^{j\phi_0}e^{j2\pi f_DmT_{PRI}},\qquad
RD[p,q]=\sum_{m=0}^{N_p-1}w_D[m]\,y[m,q]\,e^{-j2\pi pm/N_p}
$$

$$
f_D=\frac{2v}{\lambda},\qquad \Delta f=\frac{PRF}{N_p},\qquad \Delta v=\frac{\lambda}{2T_{CPI}},\qquad v_{max}=\frac{\lambda PRF}{4}
$$

$$
G_w=\frac{|\sum w|^2}{\sum w^2},\qquad |Z(\delta)|\approx N_p|\text{sinc}(\delta)|,\qquad \gamma=P_{noise}\ln\frac1{P_{fa}}
$$

$$
\hat R=\frac c2\Big(\frac{\hat q}{f_s}+\frac{\hat f_D}{k}\Big),\qquad \hat v=\frac\lambda2\hat f_D
$$

## M4.13 Common mistakes and limitations

**Common mistakes**
- Using the Doppler gain $N_p$ when a window is applied. Use $|\sum w|^2/\sum w^2$.
- Forgetting `fftshift`: without it, zero Doppler is at bin 0 and negative velocities are in the upper half.
- Taking the apparent velocity as the true one. Anything beyond $\pm37.5$ m/s is folded back.
- Comparing the estimated range with the range at pulse 0. The estimate refers to the middle of the CPI.
- Treating a peak next to a very strong target as a real target. It can be leakage (M4.7).
- Reading the 1.17 m/s bin spacing as guaranteed resolution; use $2\Delta v$.

**Limitations of Milestone 4**
- The detector is still a fixed threshold with known noise power; CFAR and ROC curves are Milestone 5.
- The target stays in one range cell during the CPI (no range migration), and has a constant velocity (no acceleration, which would spread it over bins).
- Velocity ambiguity is observed but not resolved. Resolving it needs a second PRF.
- Peaks from the same strong target (leakage) are not suppressed.
- Accuracy results are measured by Monte Carlo here; the theoretical bound (CRLB) is Milestone 6.

**Next: Milestone 5 (Statistical detection).** We will replace the fixed threshold by a proper detector: hypothesis testing and the Neyman-Pearson criterion, then CA-CFAR and OS-CFAR that adapt to the local noise, and ROC curves of detection probability against false-alarm probability.

---

# Milestone 5 — Statistical detection: Neyman-Pearson, ROC and CFAR

**Deliverable:** a statistical detection engine. The range-Doppler map of Milestone 4 is turned into detections with a *guaranteed* false-alarm probability. We derive the optimal (Neyman-Pearson) test, the exact $P_d$ and $P_{fa}$ formulas, ROC curves, and two adaptive detectors (CA-CFAR and OS-CFAR) for noise whose level is not known. All results are checked by Monte Carlo simulation.

| Item | Value |
| ---- | ----- |
| Code | `src/radar/detection/hypothesis_testing.py`, `src/radar/detection/cfar.py`, `src/radar/visualization/detection_plots.py` |
| Entry point | `scripts/run_detection_demo.py` (about 25 s) |
| Tests | `tests/test_detection.py` (23 new tests; 134 in total, all passing) |
| Figures | `results/figures/m5_*.png` |

## M5.0 Learning roadmap

1. **Detection as hypothesis testing.** The two hypotheses and the two kinds of error.
2. **The Neyman-Pearson test.** The best possible detector, and why it reduces to "compare $\lvert z\rvert^2$ with a threshold".
3. **$P_{fa}$, $P_d$ and the required SNR.** Exact formulas for a constant and a fluctuating target.
4. **ROC curves.** The whole trade-off in one picture.
5. **Matched filter against energy detector.** A detection-theory proof that the correlation of M3 is needed.
6. **CA-CFAR.** What to do when the noise level is not known; derivation of the threshold factor and the CFAR loss.
7. **OS-CFAR.** Robustness against other targets in the training cells.
8. **CFAR on our real map.** Correlated cells, the effective number of cells, calibration.
9. **Demonstrations.** Changing noise level and masking.

*Why this order.* Items 1 to 3 give the optimal detector when the noise power is known, item 4 and 5 show how to read its performance, and items 6 to 9 remove the unrealistic assumption "the noise power is known".

## M5.1 The detection problem

**Problem it solves.** After M3 and M4 every cell of the range-Doppler map holds one complex number $z$. We must decide, cell by cell, whether it contains a target. This is a decision under uncertainty, so we need a precise model of the two possibilities.

**Terms.**
- *Hypothesis $H_0$:* only noise is present. *Hypothesis $H_1$:* a target and noise are present.
- *False alarm:* deciding $H_1$ when $H_0$ is true; probability $P_{fa}$. *Detection:* deciding $H_1$ when $H_1$ is true; probability $P_d$. *Miss:* $1-P_d$.
- *SNR in the cell:* $S=A^2/\sigma^2$, with $A$ the target amplitude and $\sigma^2$ the noise power *in that cell of the map* (including all gains of M3 and M4).

**Model.** From M3.4 and M4.5 the noise in the map is circular complex Gaussian, so

$$
H_0:\ z=n,\qquad H_1:\ z=A\,e^{j\phi}+n,\qquad n\sim\mathcal{CN}(0,\sigma^2).
$$

The phase $\phi$ is unknown (it depends on the exact range to a fraction of a wavelength of 3 cm). The two densities are

$$
p(z\mid H_0)=\frac1{\pi\sigma^2}e^{-\lvert z\rvert^2/\sigma^2},\qquad
p(z\mid H_1)=\frac1{\pi\sigma^2}e^{-\lvert z-Ae^{j\phi}\rvert^2/\sigma^2}.
$$

**Meaning.** Miss and false alarm cannot both be made small by just choosing a different threshold: lowering the threshold raises both $P_d$ and $P_{fa}$. A radar has a fixed budget for false alarms (for example one per scan), so the design problem is: *maximise $P_d$ for a given $P_{fa}$*.

> **Key result:** $H_0:z=n$ against $H_1:z=Ae^{j\phi}+n$; the goal is the largest $P_d$ at a fixed $P_{fa}$.

## M5.2 The Neyman-Pearson test

**Problem it solves.** Among all possible decision rules, which one has the highest $P_d$ for a given $P_{fa}$?

**Terms.**
- *Likelihood ratio* $\Lambda(z)=p(z\mid H_1)/p(z\mid H_0)$.
- *Neyman-Pearson lemma:* the rule "decide $H_1$ if $\Lambda(z)>\eta$", with $\eta$ chosen so that $P(\Lambda>\eta\mid H_0)=P_{fa}$, is the most powerful test. (No other rule with the same $P_{fa}$ has a higher $P_d$.)

**Derivation (known phase first).**

$$
\ln\Lambda(z)=\frac{-\lvert z-Ae^{j\phi}\rvert^2+\lvert z\rvert^2}{\sigma^2}
=\frac{2A\,\mathrm{Re}\{e^{-j\phi}z\}-A^2}{\sigma^2}.
$$

Everything except $\mathrm{Re}\{e^{-j\phi}z\}$ is a constant, so the test is "compare $\mathrm{Re}\{e^{-j\phi}z\}$ with a threshold". This is the coherent detector, and it also shows that the matched filter of M3 (correlation with the known signal) is the sufficient statistic.

*Unknown phase.* Average $p(z\mid H_1)$ over $\phi$ uniform in $[0,2\pi)$. Write $z=\lvert z\rvert e^{j\theta}$:

$$
\Lambda(z)=\frac1{2\pi}\int_0^{2\pi}\exp\!\Big(\frac{2A\lvert z\rvert\cos(\theta-\phi)-A^2}{\sigma^2}\Big)d\phi
=e^{-A^2/\sigma^2}\,I_0\!\Big(\frac{2A\lvert z\rvert}{\sigma^2}\Big),
$$

where $I_0$ is the modified Bessel function. $I_0$ is a strictly increasing function of $\lvert z\rvert$, so $\Lambda>\eta$ is equivalent to $\lvert z\rvert^2>\gamma$ for some $\gamma$. The optimal detector is a **square-law detector with a threshold**:

$$
\lvert z\rvert^2\ \underset{H_0}{\overset{H_1}{\gtrless}}\ \gamma.
$$

The same test is optimal for *every* value of $A$, so the threshold does not need the target amplitude (a "uniformly most powerful" test for this model). This is why a radar can set its threshold without knowing the target.

**Sanity check.** *Limit:* for $A\to0$, $\Lambda\to1$ and the test carries no information, as expected. The test of M3 ($\lvert y\rvert^2>N\sigma^2\ln(1/P_{fa})$) is exactly this test at the output of the matched filter. Agreed.

> **Key result:** the Neyman-Pearson detector is the square-law detector $\lvert z\rvert^2>\gamma$ with $\gamma$ set by $P_{fa}$ only.

## M5.3 $P_{fa}$, $P_d$ and the required SNR

**Problem it solves.** We must set $\gamma$ from the allowed $P_{fa}$ and then predict $P_d$ for a given SNR.

**Terms.**
- *Swerling 0 (constant target):* $A$ is fixed. *Swerling 1 (fluctuating target):* $A$ is a complex Gaussian, so $\lvert A\rvert^2$ is exponential with mean $S\sigma^2$; this is a typical aircraft whose echo changes with aspect angle.
- *Marcum Q function* $Q_1(a,b)$: the tail probability of a Rician variable.

**Derivation.**

*False alarm.* Under $H_0$, $\lvert z\rvert^2$ is exponential with mean $\sigma^2$ (M3.4):

$$
P_{fa}=P(\lvert z\rvert^2>\gamma\mid H_0)=e^{-\gamma/\sigma^2}\quad\Longrightarrow\quad\gamma=\sigma^2\ln\frac1{P_{fa}}.
$$

*Constant target.* Under $H_1$, $2\lvert z\rvert^2/\sigma^2$ is non-central chi-square with 2 degrees of freedom and non-centrality $2S$, so

$$
P_d=Q_1\!\Big(\sqrt{2S},\ \sqrt{2\ln(1/P_{fa})}\Big).
$$

*Fluctuating target.* Now $z\sim\mathcal{CN}(0,\sigma^2(1+S))$, so $\lvert z\rvert^2$ is again exponential, with mean $\sigma^2(1+S)$:

$$
P_d=\exp\!\Big(-\frac{\gamma}{\sigma^2(1+S)}\Big)=P_{fa}^{\,1/(1+S)}.
$$

**Meaning and example.** For $P_{fa}=10^{-6}$ we get $\gamma=13.8\,\sigma^2$ (11.4 dB above the noise power). A fluctuating target needs much more SNR than a constant one, because the probability of a deep fade is high: the curve of $P_d$ is flat.

| $P_d$ | $P_{fa}$ | Constant target | Fluctuating target |
| ----- | -------- | --------------- | ------------------ |
| 0.5 | $10^{-4}$ | 9.40 dB | 10.89 dB |
| 0.5 | $10^{-6}$ | 11.24 dB | 12.77 dB |
| 0.9 | $10^{-4}$ | 11.75 dB | 19.37 dB |
| 0.9 | $10^{-6}$ | 13.18 dB | 21.14 dB |
| 0.9 | $10^{-8}$ | 14.23 dB | 22.40 dB |
| 0.99 | $10^{-6}$ | 14.49 dB | 31.38 dB |

**Sanity checks.** (1) *Limit:* with $S=0$, both formulas give $P_d=P_{fa}$. (2) *Second method:* Monte Carlo on one cell (200 000 trials per point, 18 SNR points). The largest difference between measured and theoretical $P_d$ is 0.0016, for the three $P_{fa}$ values. For the fluctuating target at 16 dB and $P_{fa}=10^{-4}$, theory gives 0.7980 and the simulation 0.7995. (3) The noise-only false-alarm rate of 2 million complex samples agrees with $e^{-\gamma/\sigma^2}$ within 10 %. Agreed.

> **Key result:** $\gamma=\sigma^2\ln(1/P_{fa})$; $P_d=Q_1(\sqrt{2S},\sqrt{2\ln(1/P_{fa})})$ (constant) and $P_d=P_{fa}^{1/(1+S)}$ (fluctuating). For $P_d=0.9$, $P_{fa}=10^{-6}$: 13.2 dB and 21.1 dB.

## M5.4 ROC curves

**Problem it solves.** One plot that shows the performance of a detector at all thresholds.

**Terms.** *ROC (receiver operating characteristic):* the curve of $P_d$ against $P_{fa}$ as the threshold $\gamma$ moves from $\infty$ (point $(0,0)$) to $0$ (point $(1,1)$), for a given SNR.

**How to read it.** From the formulas of M5.3, for a given $S$ we compute the pair $(P_{fa}(\gamma),P_d(\gamma))$ for each $\gamma$. The curve is always increasing and above the diagonal $P_d=P_{fa}$ (the "coin toss" line). A higher SNR bends the curve towards the top-left corner. The Neyman-Pearson lemma says that no other detector has a ROC curve above the one of the square-law detector.

**Meaning and example.** At 11 dB and $P_{fa}=10^{-4}$ a constant target is detected with $P_d=0.80$. At the same SNR and $P_{fa}$ a fluctuating target has only $0.51$ (read from the figure), because of the fades. The dots in the figure are Monte Carlo measurements and lie on the curves.

**Sanity check.** Monotonicity and the limits $P_d\to1$ for $P_{fa}\to1$ are tested (`test_roc_is_monotone`), and the Monte Carlo points agree with the theory (M5.3).

> **Key result:** a ROC curve is the parametric curve $(P_{fa}(\gamma),P_d(\gamma))$; higher SNR moves it towards the top-left; the NP detector is the upper envelope of all detectors.

## M5.5 Matched filter against energy detector

**Problem it solves.** Is the correlation of M3 really necessary? We could also just sum the energy of the 400 samples of the pulse without knowing the waveform.

**Terms.** *Energy detector:* $T=\sum_{i=1}^{N}\lvert x_i\rvert^2$ compared with a threshold; it does not use the waveform (non-coherent). It is optimal only when the signal is a random Gaussian waveform.

**Derivation.** With the statistic scaled by $2/\sigma^2$: $T\sim\chi^2_{2N}$ under $H_0$ and non-central $\chi^2_{2N}$ with non-centrality $2NS_1$ under $H_1$, where $S_1$ is the SNR per sample. The threshold is the $(1-P_{fa})$ quantile of $\chi^2_{2N}$. The matched filter, by M3.2, has output SNR $N S_1$ and then uses the single-cell formulas of M5.3.

**Meaning and example.** For $N=400$, $P_{fa}=10^{-6}$ and $P_d=0.9$, the matched filter needs an input SNR of $-12.84$ dB per sample (that is $13.18-26.02$). The energy detector needs $-4.71$ dB. *The matched filter is 8.1 dB better.* Energy detection loses because the noise in the samples that do not carry signal energy is also integrated, and because it cannot use the known phase structure.

**Sanity check.** *Limit:* for $N=1$ both detectors are the same square-law test; the test confirms that the energy-detector formula equals $P_d$ of M5.3 (`test_matched_filter_beats_energy_detector`). Agreed.

> **Key result:** matched-filter detector: $S_{out}=NS_1$; energy detector needs about 8 dB more input SNR for $N=400$ ($P_d=0.9$, $P_{fa}=10^{-6}$).

## M5.6 Why a fixed threshold is not enough

**Problem it solves.** $\gamma=\sigma^2\ln(1/P_{fa})$ needs the noise power $\sigma^2$. In M3 and M4 we simply knew it. A real receiver does not: noise changes with temperature, with interference, with jammers and with sea or ground clutter, and it changes along range.

**What happens.** If the real noise is $\kappa\sigma^2$ and the threshold is designed for $\sigma^2$, the false-alarm rate becomes $P_{fa}^{1/\kappa}$. For $P_{fa}=10^{-6}$ and $\kappa=10$ (10 dB more noise) this is $10^{-0.6}=0.25$: **a quarter of all cells are false alarms**, instead of one in a million. Setting the threshold for the highest noise instead loses sensitivity everywhere else.

**Idea of CFAR (constant false alarm rate).** Estimate the noise level around every cell under test (CUT) from its neighbours, the *training cells*, and multiply it by a factor $\alpha$ chosen only from $P_{fa}$ and the number of training cells. The *guard cells* next to the CUT are left out, because a target's own mainlobe spreads into them (M3.6 and M4.4) and would raise the estimate.

> **Key result:** a threshold designed for the wrong noise level changes $P_{fa}$ to $P_{fa}^{1/\kappa}$; CFAR estimates the level from training cells.

## M5.7 CA-CFAR (cell-averaging)

**Problem it solves.** Derive the factor $\alpha$ so that the false-alarm probability is *exactly* $P_{fa}$ whatever the (unknown) noise level, and find the price of estimating the noise.

**Terms.**
- $N$: number of training cells; $Z=\sum_{i=1}^{N}x_i$ their summed power, $x_i$ i.i.d. exponential with unknown mean $\sigma^2$.
- *CA-CFAR threshold:* $\gamma=\alpha\,Z/N$.
- *CFAR loss:* the extra SNR needed, compared with a detector that knows $\sigma^2$, for the same $P_d$ and $P_{fa}$.

**Derivation.** Conditioned on $Z$, the false-alarm probability of the CUT is $e^{-\gamma/\sigma^2}=e^{-\alpha Z/(N\sigma^2)}$. $Z/\sigma^2$ is Gamma-distributed with $N$ degrees of freedom, and for such a variable $E[e^{-sX}]=(1+s)^{-N}$. Hence

$$
P_{fa}=E\big[e^{-\alpha Z/(N\sigma^2)}\big]=\Big(1+\frac{\alpha}{N}\Big)^{-N}
\quad\Longrightarrow\quad
\boxed{\alpha=N\big(P_{fa}^{-1/N}-1\big)}.
$$

$\sigma^2$ has disappeared from the result: the false-alarm rate is *constant*. For a fluctuating target the CUT is exponential with mean $\sigma^2(1+S)$, and the same steps give

$$
P_d=\Big(1+\frac{\alpha}{N(1+S)}\Big)^{-N}.
$$

**Meaning and example.** For $N\to\infty$, $P_{fa}^{-1/N}-1\approx\ln(1/P_{fa})/N$, so $\alpha\to\ln(1/P_{fa})$: the known-noise threshold of M5.3. For a finite $N$, $\alpha$ is larger, because the estimate itself is noisy, and a larger threshold costs sensitivity:

| $N$ | $\alpha$ ($P_{fa}=10^{-6}$) | CFAR loss at $P_d=0.9$ (fluctuating) |
| --- | ------------------------- | ------------------------------------ |
| 8 | 36.99 | 4.27 dB |
| 16 | 21.94 | 2.01 dB |
| 32 | 17.28 | 0.97 dB |
| 64 | 15.42 | 0.48 dB |
| 140 | 14.52 | 0.22 dB |
| 324 | 14.11 | 0.09 dB |
| $\infty$ | 13.82 | 0 |

**Sanity checks.** (1) *Limit* $N\to\infty$ agrees (`test_ca_alpha_formula_and_limit`); $S=0$ gives $P_d=P_{fa}$. (2) *Monte Carlo:* on 524 288 independent exponential cells the measured false-alarm rate at $P_{fa}=10^{-3}$ is within 12 % of the design value. (3) *Scale invariance:* multiplying all data by 100 gives exactly the same detections for CA-CFAR, while the fixed threshold produces more than 50 times more false alarms (`test_cfar_is_scale_invariant_and_fixed_threshold_is_not`). Agreed.

> **Key result:** $\alpha=N(P_{fa}^{-1/N}-1)$ gives a constant false-alarm rate for any noise level; the price is the CFAR loss, which falls with $N$ (1 dB at $N=32$, 0.2 dB at $N=140$).

## M5.8 OS-CFAR (ordered statistic)

**Problem it solves.** CA-CFAR assumes that the training cells contain only noise. If another target is there, it raises the average and *masks* the target under test. OS-CFAR uses an order statistic instead of the mean.

**Terms.** *Order statistic:* sort the $N$ training cells, $x_{(1)}\le\dots\le x_{(N)}$, and use $x_{(k)}$. A typical choice is $k=0.75\,N$. *Masking:* a missed target caused by an interfering target in the training cells.

**Derivation.** The threshold is $\gamma=\alpha\,x_{(k)}$. For $N$ i.i.d. exponential cells with mean $\sigma^2=1$ the order statistic can be written as a sum of independent exponential variables (the Rényi representation):

$$
x_{(k)}=\sum_{i=0}^{k-1}\frac{E_i}{N-i},\qquad E_i\ \text{i.i.d. exponential(1)}.
$$

Then, using $E[e^{-sE}]=1/(1+s)$ for each term,

$$
P_{fa}=E\big[e^{-\alpha x_{(k)}}\big]=\prod_{i=0}^{k-1}\frac{N-i}{N-i+\alpha},
$$

which is solved numerically for $\alpha$ (`os_cfar_alpha`). Again $\sigma^2$ cancels, so the rate is constant. Check for $k=1$: $P_{fa}=N/(N+\alpha)$, which is the formula for the smallest of $N$ exponentials, as it should be.

**Meaning and example.** With $N=140$ and $k=105$ at most $35$ cells can be much larger than the rest without changing $x_{(105)}$. One strong target occupies only one or two training cells, so OS-CFAR ignores it. The price is a slightly higher CFAR loss than CA in homogeneous noise.

**Sanity check.** *Monte Carlo:* on independent cells the false-alarm rate at $10^{-3}$ is within 12 % of design; the root of the product formula satisfies the equation to $10^{-6}$ (`test_os_alpha_solves_pfa_equation`). The masking experiment is in M5.10. Agreed.

> **Key result:** $P_{fa}=\prod_{i=0}^{k-1}\frac{N-i}{N-i+\alpha}$; OS-CFAR is not affected by up to $N-k$ interfering cells.

## M5.9 CFAR on the real map: correlated cells

**Problem it solves.** The derivations above assume that the $N$ training cells are *independent*. In our map they are not: the range sampling is $f_s=2B$ (neighbouring range cells have correlation $0.64$ before windowing, M3.4), and the windows spread each target and each noise value over several cells. What does this do to $P_{fa}$?

**Terms.**
- *Effective number of cells* $N_{eff}$: the number of independent cells that would give the same variance of the training mean.

**What we observe.** Noise-only maps (10 maps of $64\times3200$, 2 048 000 cells, Hamming windows) with the design $P_{fa}=10^{-4}$ and $N=140$:

| Detector | Measured $P_{fa}$ / design |
| -------- | -------------------------- |
| fixed threshold, known noise | 0.92 |
| CA-CFAR, $\alpha$ from $N=140$ | **2.95** |
| OS-CFAR, $\alpha$ from $N=140$ | **2.84** |

The false-alarm rate is about three times too high. The training mean has a larger variance than for independent cells, so the formula of M5.7 underestimates $\alpha$.

**Derivation of $N_{eff}$.** For the mean of $N$ exponential variables with power correlation $\lvert\rho_{ij}\rvert^2$ ($\rho_{ij}$ is the complex correlation of cells $i$ and $j$):

$$
\mathrm{Var}(\bar x)=\frac{\sigma^4}{N^2}\sum_{i,j}\lvert\rho_{ij}\rvert^2\ \equiv\ \frac{\sigma^4}{N_{eff}}
\quad\Longrightarrow\quad
N_{eff}=\frac{N^2}{\sum_{i,j}\lvert\rho_{ij}\rvert^2}.
$$

The correlation of our map is separable: $\rho=r_R(\Delta q)\,r_D(\Delta p)$ with $r_R$ the normalised autocorrelation of the (windowed) matched-filter taps and $r_D(\Delta p)=\sum_mw^2[m]e^{j2\pi\Delta p\,m/N_p}/\sum_mw^2[m]$. The double sum is evaluated with the number of cell pairs for each lag (`effective_training_cells`). Then $\alpha$ is taken from M5.7 with $N_{eff}$ in place of $N$ (the Gamma distribution with the same mean and variance).

**Results.** For the footprint used here (guard $\pm3$ range, $\pm2$ Doppler cells; training $\pm12$, $\pm3$; $N=140$): $N_{eff}=25.9$ with Hamming windows and $75.9$ with no windows, i.e. much smaller than 140. For $P_{fa}=10^{-4}$:

| Detector | $\alpha$ | Measured $P_{fa}$ / design |
| -------- | -------- | -------------------------- |
| CA, $N=140$ | 9.52 | 2.95 |
| CA, $N_{eff}=25.9$ | 11.06 | **0.98** |
| CA, Monte Carlo calibrated | 10.79 | 1.13 |
| OS, $N=140$ | 7.05 | 2.84 |
| OS, Monte Carlo calibrated | 8.02 | **1.08** |

*Calibration.* The factor $\alpha$ is the $(1-P_{fa})$ quantile of "cell power divided by its noise estimate" over noise-only maps (`calibrate_alpha`; 40 maps, 8.2 million cells). It uses the real statistics of the map and has no model assumption, and the numbers above are measured on *separate* test maps.

A first attempt to use the same $N_{eff}$ idea for OS-CFAR (smaller $N$ and a proportional rank $k$) over-corrected: the measured rate was only 0.2 to 0.35 of the design value. It is therefore not used; OS-CFAR uses the Monte Carlo calibration.

**Meaning.** The CFAR property (rate independent of the noise level) still holds exactly under correlation, since scaling the data scales all the cells equally; only the *value* of the rate shifts. The effective number of cells ($\approx26$) also gives the real CFAR loss: about $1.2$ dB at $P_{fa}=10^{-6}$ (fluctuating target, $P_d=0.9$), not the $0.22$ dB of $N=140$. Using a larger training region reduces it.

**Sanity checks.** $N_{eff}$ is below $N$, and smaller with Hamming than without (`test_effective_training_cells`); with the design $N$, 5 noise maps give a rate more than 1.4 times the design, and with $N_{eff}$ the rate is within 25 % of it (`test_correlated_noise_needs_n_eff`); calibrated OS-CFAR on separate maps is within 30 % (`test_calibrated_alpha_on_correlated_noise`). Agreed.

> **Key result:** correlation between cells makes the textbook $\alpha$ too small (3 times too many false alarms here). Use $N_{eff}=N^2/\sum\lvert\rho_{ij}\rvert^2$ for CA-CFAR, or calibrate $\alpha$ by Monte Carlo (CA and OS).

## M5.10 CFAR on the range-Doppler map: two demonstrations

**Algorithm (2-D CFAR).**
1. Power map $P=\lvert RD\rvert^2$ (M4).
2. For every cell, the training region is a $7\times25$ rectangle (Doppler $\times$ range) around it, minus the $5\times7$ guard rectangle in the middle: $N=175-35=140$ cells.
3. Noise estimate: mean (CA) or the 105th smallest value (OS), computed for all cells at once with a filter (periodic in Doppler, mirrored at the range edges).
4. Threshold $=\alpha\times$ estimate; keep detected cells that are local maxima (one peak per target).
5. $\alpha$ from the $P_{fa}$ with $N_{eff}$ (CA) or the calibration (OS). Both demos below use calibrated $\alpha$ for $P_{fa}=10^{-5}$ ($\alpha_{CA}=14.12$, $\alpha_{OS}=10.29$).

**Demo A: the noise level changes along range.** Three targets at 2, 5 and 8 km with $-14$, $-21$ and $-4$ dB per sample; noise power is multiplied by 10 beyond 6 km (like a jammer or a clutter region). After processing the three targets have about $26.6$, $19.6$ and $26.6$ dB above the *local* noise.

| Detector | Cells above threshold | Peaks | True targets found | False peaks |
| -------- | --------------------- | ----- | ------------------ | ----------- |
| fixed, designed for the quiet region | 35 810 | 5 152 | 3 | **5 149** |
| fixed, designed for the noisy region | 22 | 3 | **2** | 1 |
| CA-CFAR | 30 | 4 | 3 | 1 |
| OS-CFAR | 39 | 6 | 3 | 3 |

The fixed threshold has to choose: either it is right in the quiet region and floods the noisy region with false alarms (as M5.6 predicts), or it is right in the noisy region and misses the 5 km target, which is $20.6\,\text{dB}$ against the raised threshold. Both CFAR detectors adapt within a few cells of the step and find all three. The false peaks of CFAR (1 to 3 in $205\,000$ cells each; about 2 are expected at $P_{fa}=10^{-5}$) are ordinary noise exceedances.

**Demo B: masking.** A strong target (about $39$ dB) at 3000 m and a weak one ($23.9$ dB) at 3030 m, 8 range cells away in the same Doppler row (so inside the training region):

| Detector | Threshold at the weak target | Weak target power | Targets found |
| -------- | ---------------------------- | ----------------- | ------------- |
| fixed (known noise) | 10.6 dB | 23.9 dB | 2 of 2 |
| CA-CFAR | **35.3 dB** | 23.9 dB | **1 of 2** |
| OS-CFAR | 11.2 dB | 23.9 dB | 2 of 2 |

The strong target adds about $10^{3.9}/140\approx55$ noise units to the CA mean and lifts the threshold by 24 dB, so the weak target is masked. OS-CFAR does not notice it. (The fixed threshold also finds both targets, but only because the noise is known and uniform; see Demo A.)

**Sanity checks.** CFAR holds its rate when the noise steps by 10 dB, while the fixed threshold fails (`test_cfar_holds_pfa_when_noise_level_steps`). The masking result is reproduced by the test `test_ca_masked_by_interferer_but_os_is_not`. The weak-target scenario of M4 (three targets 16 to 17 dB below the noise per sample) is found by CA-CFAR with $N_{eff}$ (`test_end_to_end_weak_targets_with_ca_cfar`). Agreed.

> **Key result:** CFAR keeps $P_{fa}$ when the noise level changes (fixed threshold: 5 149 false peaks or a missed target); OS-CFAR also survives a nearby interfering target where CA-CFAR masks the weak target.

## M5.11 Implementation

| Function / class | File | Purpose |
| ---------------- | ---- | ------- |
| `threshold_for_pfa`, `pfa_for_threshold` | `detection/hypothesis_testing.py` | $\gamma=\sigma^2\ln(1/P_{fa})$ and its inverse |
| `pd_nonfluctuating`, `pd_swerling1`, `pd_model` | `detection/hypothesis_testing.py` | $P_d$: Marcum Q and $P_{fa}^{1/(1+S)}$ |
| `required_snr_db(pd, pfa, model)` | `detection/hypothesis_testing.py` | SNR for a given $P_d$ and $P_{fa}$ |
| `roc_curve(snr_db, model)` | `detection/hypothesis_testing.py` | $(P_{fa},P_d)$ arrays |
| `energy_detector_pd`, `matched_filter_detector_pd` | `detection/hypothesis_testing.py` | The two detectors of M5.5 |
| `CFARConfig` | `detection/cfar.py` | Guard and training regions; `footprint`, `n_train` |
| `ca_cfar_alpha`, `os_cfar_alpha`, `os_cfar_pfa`, `ca_cfar_pd_swerling1` | `detection/cfar.py` | Threshold factors and CA-CFAR $P_d$ |
| `effective_training_cells(cfg, pulse, range_window, doppler_window)` | `detection/cfar.py` | $N_{eff}$ of M5.9 |
| `noise_estimate_map`, `design_alpha`, `calibrate_alpha` | `detection/cfar.py` | Local estimate; theory $\alpha$; Monte Carlo $\alpha$ |
| `cfar_detect(rd, cfg, pfa, kind, k, n_eff, alpha)` | `detection/cfar.py` | CA or OS detection on a map; returns `CFARResult` (detections, threshold map, $\alpha$) |
| `fixed_threshold_detect`, `detections_to_peaks` | `detection/cfar.py` | The M4 detector; detected cells to `RDPeak` list (works with `estimate_targets` of M4) |

The planned `energy_detector.py` and `matched_filter_detector.py` of the architecture were implemented inside `hypothesis_testing.py`, as they are short.

```bash
python scripts/run_detection_demo.py     # prints all tables above, saves results/figures/m5_*.png
pytest                                   # 134 tests
```

## M5.12 Validation summary

| Test group | What it proves | Result |
| ---------- | -------------- | ------ |
| Threshold | $\gamma\leftrightarrow P_{fa}$ round trip; noise-only rate equals $e^{-\gamma/\sigma^2}$ (10 %) | Pass |
| $P_d$ formulas | $P_d=P_{fa}$ at $S=0$; monotone; required SNR 13.2 and 21.1 dB | Pass |
| Monte Carlo $P_d$ | constant and fluctuating target agree with theory within 0.004 (400 000 trials) | Pass |
| ROC | monotone, limits | Pass |
| Detector comparison | matched filter needs $13.18-26.02$ dB; energy detector $>6$ dB worse; $N=1$ equal | Pass |
| CFAR geometry | $N=140$; guard excluded; invalid sizes rejected | Pass |
| CFAR factors | $\alpha_{CA}$ formula and $N\to\infty$ limit; OS product equals $P_{fa}$ to $10^{-6}$ | Pass |
| CFAR on independent cells | false-alarm rate within 12 % for CA and OS | Pass |
| Scale invariance | CFAR detections unchanged for $\times100$ noise; fixed threshold fails | Pass |
| Noise step | CA-CFAR holds $10^{-4}$ on both sides of a 10 dB step | Pass |
| Correlated map | design $\alpha$ over-alarms ($>1.4\times$); $N_{eff}$ within 25 %; calibration within 30 % | Pass |
| Masking | CA misses the weak target, OS finds it | Pass |
| End to end | three weak targets found by CA-CFAR | Pass |

All 134 tests pass (111 from Milestones 1 to 4, and 23 new).

## M5.13 Results

| | |
| --- | --- |
| <img src="results/figures/m5_roc.png" alt="ROC curves" width="100%"> | <img src="results/figures/m5_pd_vs_snr.png" alt="Pd against SNR" width="100%"> |
| **ROC curves.** Constant (solid) and fluctuating (dashed) target at four SNRs; black dots are Monte Carlo. | **$P_d$ against SNR.** Three false-alarm probabilities, both target models; the dots are Monte Carlo. |
| <img src="results/figures/m5_detectors.png" alt="Matched filter against energy detector" width="100%"> | <img src="results/figures/m5_cfar_loss.png" alt="CFAR loss" width="100%"> |
| **Matched filter against energy detector.** $N=400$; the dotted lines mark $P_d=0.9$, 8.1 dB apart. | **CFAR loss.** CA-CFAR $P_d$ for several $N$ (left) and the loss against $N$ (right). |
| <img src="results/figures/m5_nonhomogeneous.png" alt="Changing noise level" width="100%"> | <img src="results/figures/m5_masking.png" alt="Masking" width="100%"> |
| **Changing noise.** Power (grey), the two fixed thresholds and the CFAR thresholds; the CFAR thresholds follow the 10 dB step at 6 km. | **Masking.** The CA threshold rises by about 24 dB around the strong target and hides the weak one; OS-CFAR stays flat. |

## M5.14 Summary table of key results

| Quantity | Formula | Value |
| -------- | ------- | ----- |
| Optimal detector | $\lvert z\rvert^2>\gamma$ (NP, unknown phase) | |
| Threshold | $\gamma=\sigma^2\ln(1/P_{fa})$ | 13.8 $\sigma^2$ at $10^{-6}$ |
| $P_d$, constant target | $Q_1(\sqrt{2S},\sqrt{2\ln(1/P_{fa})})$ | 13.2 dB for 0.9 at $10^{-6}$ |
| $P_d$, fluctuating target | $P_{fa}^{1/(1+S)}$ | 21.1 dB for 0.9 at $10^{-6}$ |
| Matched filter against energy detector | $S_{out}=NS_1$ | 8.1 dB for $N=400$ |
| Wrong noise level | $P_{fa}\to P_{fa}^{1/\kappa}$ | 0.25 for $\kappa=10$ at $10^{-6}$ |
| CA-CFAR factor | $N(P_{fa}^{-1/N}-1)$ | 14.5 for $N=140$ at $10^{-6}$ |
| OS-CFAR | $\prod(N-i)/(N-i+\alpha)$ | numerical |
| CFAR loss (CA, $P_d=0.9$) | | 0.97 dB at $N=32$; 0.22 dB at $N=140$ |
| Effective cells | $N^2/\sum\lvert\rho_{ij}\rvert^2$ | 25.9 of 140 (Hamming) |

## M5.15 Formula sheet

$$
H_0:z=n,\quad H_1:z=Ae^{j\phi}+n,\qquad \Lambda=e^{-A^2/\sigma^2}I_0\!\Big(\frac{2A\lvert z\rvert}{\sigma^2}\Big)\ \Rightarrow\ \lvert z\rvert^2\gtrless\gamma
$$

$$
P_{fa}=e^{-\gamma/\sigma^2},\qquad P_d^{(0)}=Q_1\Big(\sqrt{2S},\sqrt{2\ln\tfrac1{P_{fa}}}\Big),\qquad P_d^{(1)}=P_{fa}^{1/(1+S)}
$$

$$
\text{CA: }\ \gamma=\frac{\alpha}{N}\sum_{i=1}^Nx_i,\quad \alpha=N\big(P_{fa}^{-1/N}-1\big),\quad P_d^{(1)}=\Big(1+\frac{\alpha}{N(1+S)}\Big)^{-N}
$$

$$
\text{OS: }\ \gamma=\alpha\,x_{(k)},\quad P_{fa}=\prod_{i=0}^{k-1}\frac{N-i}{N-i+\alpha},\qquad
N_{eff}=\frac{N^2}{\sum_{i,j}\lvert\rho_{ij}\rvert^2}
$$

## M5.16 Common mistakes and limitations

**Common mistakes**
- Using the textbook CFAR factor on a map whose cells are correlated. It gave 3 times the design false-alarm rate here.
- Taking the "SNR" in the formulas as the input SNR. It is the SNR in the *cell* after all coherent gains (M3, M4).
- Putting no guard cells: the target's own mainlobe raises the estimate and the target suppresses itself.
- Designing for a constant target and then using it on aircraft: the fluctuating target needs 8 dB more at $P_d=0.9$ and $P_{fa}=10^{-6}$.
- Using CA-CFAR next to other targets or at the edge of a clutter region; it masks. Use OS-CFAR there.
- Quoting a per-cell $P_{fa}$ as a false alarm *per scan*: a map has $512\,000$ cells, so $P_{fa}=10^{-6}$ is still about 0.5 false alarms per map.

**Limitations of Milestone 5**
- The noise is Gaussian and white in the model. Real clutter is non-Gaussian with heavy tails (Milestone 7).
- Only Swerling 0 and 1 targets. Swerling 2, 3 and 4 and non-coherent integration over scans are not treated.
- $\alpha$ for OS-CFAR (and the check of CA) relies on Monte Carlo calibration, which needs about $100/P_{fa}$ cells; very small $P_{fa}$ (below $10^{-6}$) cannot be calibrated this way and would need a tail model.
- Range edges use mirrored cells, which are correlated with real ones: the first and last 12 range cells are only approximately CFAR.
- OS-CFAR with $k=0.75N$ was not optimised; $k$ is a trade-off between masking robustness and CFAR loss.
- A strong target's sidelobes (M4.7) still raise the CFAR threshold around it, so weak neighbours in its row and column can be missed.

**Next: Milestone 6 (Parameter estimation).** Once a target is detected we must estimate its delay and Doppler as accurately as possible. We will derive the maximum-likelihood estimator for each parameter, compute the Cramér-Rao lower bound (the best accuracy any unbiased estimator can reach) and check by Monte Carlo that our peak-interpolation estimators of M3 and M4 reach it.
