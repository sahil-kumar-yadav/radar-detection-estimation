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

- [Milestone 1: Radar fundamentals and waveform generation](#milestone-1--radar-fundamentals-and-waveform-generation)
- [Milestone 2: Target and channel simulation](#milestone-2--target-and-channel-simulation)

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
