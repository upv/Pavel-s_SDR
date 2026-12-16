# An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation

**Pavel Uydanov** · [ORCID 0009-0008-0633-9570](https://orcid.org/0009-0008-0633-9570)  
Version 1.0 · December 16, 2026 · [DOI: 10.5281/zenodo.25275614](https://doi.org/10.5281/zenodo.25275614)

[Publication overview](README.md) · [Published PDF](eight-channel-5g-testbed.pdf) · [Zenodo record](https://zenodo.org/records/25275614)

This browser-readable edition mirrors the published report. Interactive figures are represented by static figures and Mermaid diagrams. The PDF is the version of record.

*Part I of a series on building and using a multichannel 5G research testbed.*

## Abstract

This first article in a series introduces an eight-channel 5G SDR testbed combining a PuZhi P151Q radio, NVIDIA Spark, OpenAirInterface and commercial user equipment. The experimental validation includes 30 minutes of eight-channel TX/RX transport at 30.72 MS/s per channel without recorded transport errors, a four-path conducted downlink reaching 192 Mbit/s UDP with UE-reported RI 4, and live over-the-air traffic. A separate conducted calibration experiment achieved 0.038–0.214° residual relative TX phase RMS in a held-out 20 s capture. Two-UE acquisitions extend the platform to overlapping four-stream uplinks across eight receive branches. It establishes the platform, explains the roles of OpenAirInterface and channel estimation, and reports initial experiments with their configurations and limitations. The resulting baseline supports later, focused studies of calibration, multi-user reception and real-time signal processing.

## Motivation

I study wireless communication algorithms and want to understand how they behave in a complete radio system. Simulations make it possible to isolate individual effects, but a live base station also exposes timing constraints, hardware impairments and interactions with commercial devices. I built this testbed to connect algorithm research with those practical conditions.

Software-defined radios provide access to I/Q samples, while open-source stacks such as OpenAirInterface (OAI) and srsRAN make complete 5G networks accessible to researchers. The [Sionna Research Kit](https://nvlabs.github.io/sionna/rk/index.html), built around OAI, provided a useful starting point. My setup grew from a two-channel arrangement with one commercial UE into a P151Q-based platform with eight transmit and eight receive channels and two commercial UE endpoints. This opening article connects the architecture to its measured operating points, giving readers the system context needed for later studies. The background sections explain how RF hardware, the 5G stack and channel estimation fit together.

```mermaid
flowchart LR
  RF["RF port: antenna or cable"] <--> A["Analog RF: gain and mixers"]
  A <--> C["Conversion: ADC and DAC"]
  C <--> F["FPGA and link: timed I/Q"]
  F <--> S["Software: 5G processing"]
```

*Receive processing runs from RF to software. Transmit processing follows the reverse path.*

## Contribution and related work

The contribution of this first article is a documented platform baseline: an eight-channel P151Q integrated with UHD, OpenAirInterface and commercial UEs, together with initial measurements of sample transport, end-to-end traffic, conducted phase calibration and overlapping four-stream uplink acquisition. The configurations, measurement definitions and observed limitations establish the scope of each result. Specialized algorithm comparisons and broader calibration studies are subjects for subsequent articles.

[Rouili et al.](https://niloysh.github.io/papers/conferences/2024-noms-ran-testbed.pdf) compare physical SDR, RFsimulator and UERANSIM deployments using throughput, latency, resource utilization and other metrics. Their study motivates distinguishing a working physical radio link from simulated connectivity. Here, the emphasis is on eight-channel hardware integration and explicitly separating transport counters, radio decoding counters and application measurements.

[Cammerer et al., Sionna Research Kit](https://arxiv.org/abs/2505.15848), demonstrate an OAI-based, GPU-accelerated platform with a real-time neural receiver and commercial UE. That work provides an example of algorithm deployment and evaluation. The present report establishes acquisition and calibration capabilities that can support such studies; it does not yet demonstrate a live neural-receiver gain.

[Popa et al.](https://doi.org/10.3390/s26175355) evaluate an open-source private 5G SA network using srsRAN, Open5GS and commercial equipment in a controlled OTA environment. Their configuration and radio-performance reporting provide a useful methodological reference. The present conducted phase measurements address a different question: relative alignment of eight transmit paths during one RF session.

These works provide context for different uses of experimental platforms. Throughput values are not directly ranked: bandwidth, TDD allocation, spatial layers, UE capabilities, propagation conditions and software versions differ. The present article brings together the platform architecture and its demonstrated operating points; the held-out relative phase result is one of those measurements, reported with its estimator, observation window and limitations.

## What the testbed contains

The central radio is the [P151Q from PuZhi](https://www.puzhi.com/detail/545.html), a Chinese SDR manufacturer. It combines four [Analog Devices AD9361 transceivers](https://www.analog.com/en/products/ad9361.html), each with two transmit and two receive channels, giving eight TX and eight RX channels in one unit. Each AD9361 supports a tunable channel bandwidth of up to 56 MHz; this is a per-channel capability, not four bandwidths added into one wider channel.

The AD9361 bridges analog radio signals and digital samples. On reception, its gain stages, mixers and filters bring the RF signal down to baseband, and analog-to-digital converters digitize its in-phase (I) and quadrature (Q) components. Together, I and Q describe the signal’s amplitude and phase. On transmission, the chip converts a digitally generated I/Q waveform back into an analog RF signal. Frequency synthesizers, gain control and digital filtering are integrated into the transceiver. PuZhi also specifies board-level transmit power amplification, RF/clock shielding and electrostatic-discharge protection.

The four transceivers connect to a Xilinx Zynq UltraScale+ MPSoC, identified in PuZhi’s specification as **XCZU15EG-2FFVB1156I**. In my setup, FPGA logic handles the multichannel sample paths and timing, while a **40 Gb/s Ethernet link through QSFP** carries samples to and from the NVIDIA Spark host. Spark runs the OAI base station and UHD integration. This separates RF conversion in the AD9361 chips, sample transport in the FPGA, and 5G processing on the host. A common sample timeline does not by itself establish the relative RF phase between chips; the phase-calibration experiment later in this article addresses that relationship.

```mermaid
flowchart TD
  CORE["OAI 5G Core: registration and data sessions"] <--> HOST["NVIDIA Spark: OAI gNB and UHD"]
  HOST <-->|"40 Gb/s Ethernet / QSFP"| FPGA["P151Q / XCZU15EG: FPGA timing and sample transport"]
  FPGA <--> RF0["AD9361 0: 2 TX + 2 RX"]
  FPGA <--> RF1["AD9361 1: 2 TX + 2 RX"]
  FPGA <--> RF2["AD9361 2: 2 TX + 2 RX"]
  FPGA <--> RF3["AD9361 3: 2 TX + 2 RX"]
```

*Eight TX and eight RX paths connect through antennas or conducted RF connections. Commercial UE endpoints include the Quectel RM520N-GL and a Qualcomm X65-based modem.*

| Component | Role in the testbed |
|---|---|
| P151Q with four AD9361 transceivers | Eight transmit and eight receive radio channels |
| FPGA firmware and P151Q UHD integration | Sample transport and radio access for host applications |
| NVIDIA Spark | OAI gNB processing, UHD streaming and experiment control |
| OAI 5G Core | UE registration and data-session services |
| Jetson with Quectel RM520N-GL | Commercial UE endpoint and traffic measurement |
| Dell with a Qualcomm X65-based modem | Second UE endpoint for multi-user experiments |
| AntSDR E316 | External receiver for conducted TX calibration; separately configured signal source in other experiments |
| RF cables, attenuators and eight-way splitter/combiner | Conducted signal paths and calibration connections |

The radio, host and UE endpoints are connected differently for transport, conducted RF and over-the-air experiments.

![The Spark host and P151Q radio testbed](assets/testbed.jpg)

*Lab630 testbed: the Spark host above the P151Q radio, with connected antennas and host cabling. Photograph supplied by the author.*

## Experimental configuration

The n40 transport and single-UE runs use 51 PRB, 30 kHz subcarrier spacing and 30.72 MS/s per radio channel. The allocated subcarrier span is 18.36 MHz within the 20 MHz radio-bandwidth setting. The n40 UE and n41 multi-user configurations use a 5 ms TDD period: six full downlink slots, one special slot with six downlink symbols and no uplink symbols, and three full uplink slots.

| Experiment | RF and active paths | Gain settings and load | Software or endpoint identity |
|---|---|---|---|
| Transport qualification | n40; 2365.63 MHz; 8 TX + 8 RX | 30 min monitored interval; no UE-throughput claim | OAI base revision 62a0a27fb4172bf314f7e32a840c1b32b765bc43 with P151Q integration; UHD 4.11.0 |
| Conducted UE | n40; 2365.63 MHz; 4 TX + 2 RX | TX0–3: 68.75, 63.25, 59.75, 68.75 dB; RX0–1: 53 dB; 30 dB external attenuators | Same qualified OAI/UHD package; RM520N-GL firmware RM520NGLAAR01A06M4G |
| OTA UE | n40; 2365.63 MHz; 8 TX + 8 RX | All TX: 68.75 dB; all RX: 50 dB; 15 s individual traffic tests | Same qualified package; RM520N-GL endpoint; OTA RF path |
| TX calibration | LO 2365.63 MHz; tone +125 kHz; 8 TX into E316 | TX: 55 dB; amplitude 0.25; 30 dB attenuator per path; E316 RX 46/42 dB for calibration/validation | P151Q UHD 4.11.0; E316 UHD 4.1.0; custom Walsh-waveform tools |
| Two-UE acquisition | n41; 2593.53 MHz; 8 TX + 8 RX; joint UL allocation 16 PRB | TX: 68.75 dB; RX configuration: 41 dB; offered UDP 1 Mbit/s per UE | Modified OAI multi-user/tracing build; RM520N-GL and X65-based modem |

### Conducted UE port map

The conducted experiment uses four distinct downlink paths to the four RM520N antenna ports. Only the first two P151Q paths also receive the modem uplink. P151Q panel labels and zero-based logical channel indices are shown together to make the wiring unambiguous.

| Logical path | P151Q panel ports | Passive RF path | RM520N port |
|---|---|---|---|
| TX0 / RX0 | 1TX-1 and 1RX-1 | 1:8 splitter/combiner, then 30 dB attenuation | ANT0 |
| TX1 / RX1 | 1TX-2 and 1RX-2 | 1:2 splitter/combiner, then 30 dB attenuation | ANT3 |
| TX2 | 2TX-1 | 30 dB attenuation | ANT1 |
| TX3 | 2TX-2 | 30 dB attenuation | ANT2 |

```mermaid
flowchart LR
  A["P151Q TX0 and RX0"] --- E["1:8 splitter + 30 dB"] --- I["UE ANT0"]
  B["P151Q TX1 and RX1"] --- F["1:2 splitter + 30 dB"] --- J["UE ANT3"]
  C["P151Q TX2"] --- G["30 dB attenuator"] --- K["UE ANT1"]
  D["P151Q TX3"] --- H["30 dB attenuator"] --- L["UE ANT2"]
```

*Conducted UE wiring confirmed for the reported run. The separate TX-calibration experiment combines all eight transmit paths into one reference receiver.*

Unused P151Q 2RX-1 and 2RX-2 ports were terminated in 50 ohms. The two splitter paths and the two direct attenuator paths have different insertion losses; the 30 dB attenuator values are not total calibrated path losses. This topology preserves separate UE antenna-port connections rather than combining all four downlink paths into a single UE input. The modem reported RI 4 during the conducted run; RI is channel-state feedback and does not by itself prove that every scheduled transport block used four layers.

Gain values are software settings, not measured output powers. The retained FPGA qualification identifies the custom image as FPGA20; the baseline software was built with GCC 13.3.0 for aarch64. The later multi-user executable includes additional scheduler and trace changes and is not the unchanged baseline binary. Its source revision and build identity must be treated separately when reproducing that campaign.

The confirmed RM520N firmware identifier also appears in the later multi-user preparation records; the X65 endpoint is identified there as SDXLEMUR-SD-MTP with firmware FDE.F0.3.0.1.1.GC.002. Exact host OS/kernel versions, per-run core image versions, calibrated RF output levels and the OTA antenna geometry are not established by the selected run records. These omissions limit exact replication; software settings and physical connections reported here are the verified subset.

## Experimental results at a glance

The experiments cover sample transport, a conducted UE connection, an over-the-air (OTA) connection, TX phase calibration and multi-user uplink acquisition. The table keeps each result with its configuration and measurement interval.

The single-UE measurements use band n40 at 2365.63 MHz, 51 physical resource blocks (PRB) and 30 kHz subcarrier spacing. The later two-UE acquisition uses n41 at 2593.53 MHz.

Eight TX and eight RX channels describe the radio hardware. Spatial layers describe simultaneously transmitted data streams. The conducted single-UE setup used four downlink RF paths and the modem reported RI 4; the later multi-user acquisition validated two uplink layers per UE. Uplink and downlink layer counts are distinct.

| Experiment and purpose | Configuration | Measurement interval | Main result | Scope and observed issues |
|---|---|---|---|---|
| Multichannel transport: check sample continuity | OAI with 8 TX + 8 RX at 30.72 MS/s per channel | 30 min | No recorded TX errors, RX metadata errors or RX discontinuities | Qualification of this operating point and interval |
| Conducted UE link: measure data delivery | RM520N-GL; n40; UE reports RI 4; 4 TX / 2 RX | 20 s individual tests; 180 s bidirectional test | UDP DL 192 Mbit/s; TCP DL 184 Mbit/s with four TCP streams; TCP UL 20.8 Mbit/s | 99 asynchronous TX events in one burst after streaming began |
| OTA UE link: establish live traffic | Commercial UE; n40; mostly downlink rank 1 | 15 s individual tests | UDP DL 30.9 Mbit/s; TCP DL 29.8 Mbit/s with one TCP stream; TCP UL 21.2 Mbit/s | 819 asynchronous TX events near the first UDP test, one UL decoding error and six UL DTX events |
| TX calibration: align relative phase | Eight attenuated TX paths combined into E316; RF session held open | Separate 20 s validation; 997 decoded frames | Residual phase RMS 0.038–0.214° across TX1–TX7; combined-signal/TX0 ratio 9.824 → 18.467 dB | Conducted path includes cables and combiner; calibration is session-specific |
| Multi-user acquisition: capture overlapping uplinks | Two UEs; n41; two UL layers per UE; eight RX branches | 15 scenarios × 4.2 s nominal capture | 2400 accepted four-stream transmission pairs | 14 scenarios pass reconstruction gates; one diagnostic failure; 9625 TX-counter increments |

**Measured throughput**

The throughput chart shows the conducted and OTA operating points from the table. Their RF paths, observed ranks and TCP stream counts differ, so the results do not isolate antenna efficiency. TCP streams are application connections, not MIMO spatial layers.

![Measured throughput at the reported operating points](assets/throughput.png)

*Measured endpoint throughput in two RF configurations, 11–12 December 2026.*

### Traffic measurements and repeatability

All rates below are iperf receiver-side averages over the reported measurement interval, not instantaneous peaks. Each selected load/protocol setting is represented by one retained test in its session. The load sweep is not a set of independent repeats at a fixed setting, so no between-run standard deviation or confidence interval is claimed.

| Measurement | Conducted UE | OTA UE |
|---|---|---|
| Individual test duration | 20 s | 15 s |
| UDP downlink, selected operating point | 192 Mbit/s at 200 Mbit/s offered; 514/399999 datagrams reported lost (0.13%) | 30.9 Mbit/s at 50 Mbit/s offered; 60/48361 reported lost (0.12%) |
| TCP downlink, one connection | 70.3 Mbit/s | 29.8 Mbit/s |
| TCP downlink, four connections | 184 Mbit/s aggregate | 27.9 Mbit/s aggregate |
| TCP uplink, one connection | 20.8 Mbit/s | 21.2 Mbit/s |
| Logged radio context | RSRP about −82 dBm; CQI 13–14; RI 4; DL MCS 25 | RSRP about −78 dBm; CQI 5–9; RI 1–2, mostly 1; commonly DL MCS 15 |

The conducted downlink sweep delivered 50, 100, 150, 192 and 140 Mbit/s at offered rates of 50, 100, 150, 200 and 250 Mbit/s respectively. The 250 Mbit/s overload point reported 38% UDP loss and is retained as a failed load point. iperf loss is based on the receiver's datagram sequence accounting; it is not the difference between offered and received bitrate, nor is it radio BLER. Different sender/receiver windows and buffering must be considered when interpreting those quantities.

A separate **180 s simultaneous conducted test sustained 175 Mbit/s downlink and 15.0 Mbit/s uplink**. The receiver reported 738/3281947 lost downlink datagrams (0.022%) and 0/281249 lost uplink datagrams. This adds a longer loaded observation to the short rate tests, while remaining one run in one RF configuration.

### Transport events and decoding counters

The TX diagnostic counter increments for asynchronous UHD messages other than burst acknowledgements. It counts events, not failed send calls, packets, or radio transport blocks. Detailed messages were rate-limited to eight per second and did not retain the channel identifier, so the aggregate count cannot be fully classified by event type or converted into a packet-error rate.

The conducted session logged 99 TX events over 1363650 send calls. Its first retained event occurred 64.315 s after the first TX diagnostic; the eight retained event messages include four underflows and four time errors. No later counter increase appears in the retained run. Calling this a harmless initialization transient would be unsupported. The OTA session logged 819 events over 777442 sends near the first UDP load test; its retained detailed messages show underflows, with no further counter increase in the remaining approximately 270 s of traffic.

Both sessions recorded zero RX metadata errors and zero detected RX chunk gaps. Final conducted decoding counters recorded zero DL/UL errors and zero UL DTX; the OTA counters recorded zero DL errors, one UL decoding error and six UL DTX events. These run-level counters do not supply a synchronized BLER-versus-throughput curve. A later audit also found sampled near-full-scale receive components on both conducted RX branches, especially RX1; this is a headroom limitation, not an independently established analog-clipping diagnosis.

## Background

### OpenAirInterface in the testbed

[OpenAirInterface (OAI)](https://openairinterface.org/ran/) provides the software that turns the SDR into a cellular base station. Its RAN stack implements the 5G gNB, while the separate [OAI 5G Core](https://openairinterface.org/core-network/) supplies network services for UE registration and data sessions. This testbed uses commercial modems as UEs; OAI also provides a software UE for other experimental configurations.

Within the gNB, the physical layer (PHY) processes the waveform, including coding, modulation and reception. Medium access control (MAC) schedules radio resources and manages HARQ retransmissions; radio resource control (RRC) configures the radio connection. OAI supports both a monolithic gNB and a split between a central unit (CU) and a distributed unit (DU). In the [F1 split](https://github.com/openairinterface/openairinterface5g/blob/develop/doc/F1AP/F1-design.md), the CU hosts RRC, PDCP and SDAP, while the DU hosts RLC, MAC and PHY.

The core separates connection control from packet forwarding. The **AMF** manages access and mobility signalling, the **SMF** manages data sessions, and the **UPF** forwards user packets between the RAN and a data network. Authentication and subscriber-data functions support registration. In the diagram, **N2** connects the RAN to the AMF, **N3** carries user traffic to the UPF, and **N6** connects the UPF to the data network.

![Official OpenAirInterface 5G Core architecture and roadmap](assets/oai-core-official.png)

*Official OAI 5G Core architecture and roadmap illustration. Source: [OpenAirInterface Core Network](https://openairinterface.org/core-network/), [original image](https://openairinterface.org/wp-content/uploads/2025/10/Roadmap_2025.png). Colours show the status represented in that source illustration; the figure is not a deployment inventory for this testbed.*

On this bench, OAI gNB processing runs on Spark and exchanges I/Q samples with the P151Q through the UHD integration. The open implementation makes it possible to inspect the receive chain and evaluate channel-estimation changes within a complete protocol stack. Such changes must preserve real-time processing deadlines; OAI's [L1 processing overview](https://github.com/openairinterface/openairinterface5g/blob/develop/doc/SW-archi-graph.md) explains how radio reception and PHY jobs are coordinated. The experiments reported here establish operating baselines, rather than a new estimator's performance advantage.

### From samples to a live connection

On the downlink, the OAI gNB generates the radio waveform on Spark. The P151Q integration passes samples through UHD and the Ethernet transport to the radio. On the uplink, received samples return to Spark for base-station processing. The 5G core supplies the network services needed for registration and data sessions; traffic tools measure delivery at the endpoints.

### How 5G turns samples into data

The radio transports I/Q samples, but those samples are not yet packets. For a typical 5G NR shared-data transmission, the transmitter adds error-correction redundancy using LDPC coding, maps coded bits to modulation symbols, and distributes them across spatial layers and a time–frequency resource grid. Known reference symbols are inserted alongside the data. OFDM modulation uses an inverse FFT and adds a cyclic prefix to produce the time-domain waveform sent to the radio. Some uplink configurations additionally use DFT spreading.

At the receiver, timing and frequency synchronization align the waveform. Removing the cyclic prefix and applying an FFT recovers the subcarriers. The receiver then estimates the channel, equalizes the received symbols, and converts them into soft bit decisions: likelihoods rather than immediate yes/no choices. LDPC decoding uses those likelihoods to recover the data; a CRC checks the decoded block, and HARQ supports retransmission when needed. On the uplink, these receiver operations run at the base station; on the downlink, they run in the UE. See the [5G NR PUSCH transceiver tutorial](https://arxiv.org/html/1908.04376v1).

```mermaid
flowchart TD
  A[Received I/Q samples] --> B[Timing and frequency synchronization]
  B --> C[Remove cyclic prefix and apply FFT]
  C --> D[Received time-frequency grid]
  D --> E[Extract known DM-RS pilots]
  E --> F[Estimate channel and noise]
  D --> G[MIMO equalization]
  F --> G
  G --> H[Soft bit decisions]
  H --> I[LDPC decoding and CRC]
  I --> J[Recovered data or HARQ retransmission]
```

### What channel estimation measures

A transmitted symbol arrives with its amplitude and phase changed. Reflections create delayed copies that combine differently at different frequencies; motion changes the response over time. In MIMO, each receive antenna observes a mixture of the transmitted layers. **Channel estimation** measures this effective transformation so the receiver can interpret the mixture.

For one subcarrier and one OFDM symbol, a useful model is:

```math
\mathbf{y}=\mathbf{H}\mathbf{x}+\mathbf{n}
```

Here, **x** contains transmitted layer symbols, **y** contains the observations across receive antennas, **H** is the complex channel matrix, and **n** represents noise and unmodelled interference. Each entry of **H** describes the amplitude and phase of one layer-to-receiver path, including any transmit precoding. The receiver needs an estimate of this matrix across the allocated time–frequency resources.

5G supplies known pilot symbols called **demodulation reference signals (DM-RS)**. By comparing received pilots with their expected values, the receiver estimates the channel at pilot locations, then interpolates and suppresses noise to estimate it at data locations. In a simple isolated single-stream case, a least-squares estimate is the received pilot divided by the transmitted pilot. MIMO requires separating the configured pilot ports before reconstructing the channel for each layer. See the [5G MIMO channel-estimation example](https://www.mathworks.com/help/5g/ug/generate-data-for-ai-based-5g-mimo-channel-estimation.html) and [Sionna’s estimator implementations](https://nvlabs.github.io/sionna/_modules/sionna/phy/ofdm/channel_estimation.html).

### Why the estimate matters on this testbed

The **equalizer** uses the estimated channel to compensate for distortion and separate spatial streams. An MMSE equalizer also accounts for noise and interference, avoiding excessive noise amplification when a channel direction is weak. Errors in the estimate can leave residual distortion and inter-layer interference, degrading soft decisions and increasing decoding failures. More receive antennas provide additional observations, but successful separation still depends on channel diversity, pilot design and signal quality. [Sionna’s MIMO equalization implementation](https://nvlabs.github.io/sionna/_modules/sionna/phy/ofdm/equalization.html) shows how the channel estimate and uncertainty enter this processing.

For the two-UE configuration described later, two uplink layers per UE give four transmitted layers. Where all four overlap on the same resources and all eight receive branches are processed jointly, the effective channel matrix is **8 × 4**: eight observations of four streams. This makes the bench useful for comparing estimators under real propagation, interference and hardware impairments.

A meaningful comparison should examine decoding success, block error rate, delivered throughput and processing latency under matched conditions. A smoother-looking channel estimate alone is not proof of a better receiver. Channel estimation also differs from the hardware phase calibration described below: calibration characterizes relative radio-path responses, while DM-RS estimation tracks the effective channel for the current transmission.

### Software and real-time execution

The reported transport baseline uses UHD 4.11.0 and OpenAirInterface with P151Q-specific FPGA firmware and integration patches. Results apply to the software and radio configuration used in each experiment.

Host scheduling is part of the system configuration. The tested setup assigns CPU resources to radio processing, UHD workers and network receive handling, with real-time priorities and CPU shielding where specified. A high-rate Ethernet link alone does not ensure that host processing meets radio deadlines.

## Phase calibration within an RF session

The calibration experiment achieved **0.038–0.214° residual relative TX phase RMS** across the seven non-reference paths in a separate 20 s validation capture. This demonstrates sub-quarter-degree alignment in the tested conducted RF session.

The measurement includes the complete radio, cable, attenuator and combiner paths. TX0 provides a common relative reference for the four AD9361 chips.

### Calibration waveform and estimator

Each P151Q TX path passes through a 30 dB attenuator into a QM-8PD-0206 eight-way combiner; its common port feeds the E316 RX2 input. The P151Q uses a 2365.63 MHz LO, 30.72 MS/s, 20 MHz RF bandwidth, a 55 dB TX gain setting and digital amplitude 0.25. The calibration tone is 125 kHz above the LO. The E316 records SC16 I/Q at 2 MS/s with an independent, unlocked oscillator.

A 20 ms frame separates synchronization, reference measurements and channel identification:

| Frame interval | Transmitted signal | Purpose |
|---|---|---|
| 0–0.5 ms | TX0-only pilot at LO + 300 kHz | Frame synchronization |
| 0.5–1 ms | All TX paths silent | Quiet reference interval |
| 1–2 ms | TX0-only tone at LO + 125 kHz | Common phase tracking |
| 2–18 ms | Eight 2 ms Walsh-coded slots; all eight TX active | Separate the eight complex path responses |
| 18–20 ms | All eight TX send the same tone with their applied corrections | Measure the combined signal |

Walsh codes assign a distinct sequence of +1/−1 signs to each TX path. The receiver estimates the observed carrier frequency and tracks common phase evolution using a cubic spline through the TX0 reference intervals. After removing that common phase, it averages the interior of each Walsh slot, trimming 150 microseconds from each edge. Multiplying the eight slot values by the Walsh matrix and dividing by eight recovers the complex path estimates. Each decoded frame therefore integrates eight 1.7 ms slot interiors; this is a narrowband, frame-averaged phase measurement.

For channel k, the relative phase is the argument of its complex estimate multiplied by the conjugate of TX0's estimate. Circular mean phases from a 12 s uncorrected capture are negated and applied as fixed transmit rotations while the P151Q RF session remains open. A separate 20 s capture then measures the residuals; those residuals are not used to refit the transmit corrections. Reference-receiver gain is 46 dB for calibration and 42 dB for validation. Common receiver phase tracking is applied independently to each capture.

### Residual phase metric

For each channel, RMS is the square root of the mean squared relative phase in degrees over the 997 decoded validation frames. The zero target is retained: neither the residual mean nor a fitted linear drift is subtracted. The table separately reports circular mean and sample standard deviation so that bias and variation remain visible. TX0 is the reference and is excluded from the reported range. Consecutive frames share a continuous RF session and are not 997 independent repetitions.

**Measured phase endpoints**

Mean transmit phases before and after calibration are shown relative to TX0. Unit-length vectors show phase only; their lengths do not represent measured amplitudes.

![Relative TX phases before and after calibration](assets/phase-endpoints.png)

The combined-signal/TX0 ratio rises from 9.824 to 18.467 dB after correction. The analyzer computes 20 log10 of the combined-slot amplitude divided by the decoded TX0 amplitude within each frame, then averages those dB values. Its amplitude-based coherent reference is 20 log10 of the sum of the eight decoded path magnitudes divided by the TX0 magnitude. Normalizing within each capture accommodates the different receiver gain settings.

**Residual phase after calibration**

![Residual relative TX phase RMS after calibration](assets/phase-rms.png)

*Held-out conducted validation within the same RF session; TX0 is the phase reference.*

| Channel | AD9361 relationship to TX0 | Residual mean (°) | Sample standard deviation (°) | RMS relative to zero (°) |
|---|---|---:|---:|---:|
| TX1 | Same chip | +0.010 | 0.0365 | 0.0377 |
| TX2 | Different chip | −0.164 | 0.1306 | 0.2098 |
| TX3 | Different chip | −0.168 | 0.1323 | 0.2135 |
| TX4 | Different chip | +0.033 | 0.1361 | 0.1399 |
| TX5 | Different chip | +0.038 | 0.1330 | 0.1381 |
| TX6 | Different chip | +0.057 | 0.1429 | 0.1537 |
| TX7 | Different chip | +0.056 | 0.1408 | 0.1514 |

All seven non-reference paths remain below 0.25° RMS in this held-out capture. This is a strong result for same-session relative phase alignment across four transceiver chips. Its interpretation depends on the specified integration interval and common-phase tracking; it is not an instantaneous phase-noise measurement.

The result demonstrates conducted coherent combining, not an OTA radiation pattern or array gain. Cables and the combiner are not de-embedded, and no independent instrument uncertainty budget is established. Agreement with the calculated coherent reference therefore does not establish sub-millidecibel measurement accuracy. Reopening the radio changed inter-chip phases substantially in a separate two-session check; the corrections apply to the session in which they were measured.

## Extending the bench to two users

The 14 December campaign acquired overlapping uplinks from the RM520N-GL and the X65-based modem in n41. Each UE transmitted two uplink layers, observed across eight P151Q RX branches. Joint allocations occupied 16 PRB within the 51-PRB carrier. The acquisition therefore supports an effective 8 × 4 channel model for resource elements carrying all four streams.

Fifteen scenarios combined three closed-loop SNR targets (25, 15 and 8 dB) with five interference conditions: baseline, three full-band interference settings and a partial-band condition. These are control targets and settings, not calibrated received SNR or interference-to-noise ratios. Each UE was offered 1 Mbit/s UDP traffic for 9 s. Recording started 3.2 s after traffic launch and was configured for 4.2 s per scenario, giving 63 s of nominal recording windows across the campaign. The offered load was chosen for acquisition and is not a capacity measurement.

The retained analysis accepted 160 four-stream transmission pairs per scenario, 2400 in total. Pair validation checked two distinct UEs, two layers each, eight receive branches and matching time–frequency allocation. Where payload truth was recovered from a successful HARQ transmission, it required matching generation, transport-block size and decoded payload within a 1 s bound. The original over-the-air CRC flags were retained; recovering payload truth does not turn a failed radio decoding into a successful one.

Fourteen scenarios passed the original isolated/joint waveform-reconstruction gates. The low-SNR partial-band scenario failed that gate and remains diagnostic. The recording intervals also contained 9625 TX-counter increments and sampled near-full-scale receive components. The accepted pairs and receive-antenna subsets are correlated observations, not independent replications. These acquisitions establish a usable multi-user measurement basis; this report does not claim a live decoding or throughput improvement from a new channel estimator.

![Commercial 5G USB modem with four antennas](assets/ue.jpg)

*Commercial 5G USB modem enclosure with four external antennas.*

## Measurement method and scope

Transport continuity, radio decoding outcomes and endpoint throughput are evaluated separately. Traffic tests report delivered TCP or UDP throughput; the phase experiment uses a separate validation capture after correction. The transport, throughput and phase results were collected on 11–12 December 2026, and the multi-user observations include experiments from 14 December 2026.

Results depend on RF connections, attenuation or antenna geometry, frequency, gains, UE firmware and host scheduling. The conducted UE port map and retained operating parameters are reported above. Complete replication still requires a frozen software release, exact per-run host and core-network versions, calibrated RF levels and documented OTA geometry.

## Conclusions and directions for the series

The experiments demonstrate eight-channel sample transport, commercial-UE data delivery, same-session TX phase correction and multi-user uplink acquisition on one research platform. Together, they establish a practical basis for evaluating signal-processing algorithms with real traffic. Eight spatial layers over the air, a calibrated antenna radiation pattern, sustained 61.44 MS/s operation and deployment-grade reliability remain unvalidated.

This first article establishes the system context and initial experimental baseline. Follow-up articles can examine three focused questions: how phase calibration behaves across time, frequency and RF restarts; how channel estimators and multi-user receivers compare on matched recordings; and how implementation choices affect real-time operation and reliability. A frozen reproducible release and repeated measurements under matched conditions will strengthen those studies.

## References and further reading

### Related experimental platforms

- [Rouili et al.: Evaluating Open-Source 5G SA Testbeds: Unveiling Performance Disparities in RAN Scenarios](https://niloysh.github.io/papers/conferences/2024-noms-ran-testbed.pdf) — physical, simulated and emulated RAN comparison.

- [Cammerer et al.: Sionna Research Kit: A GPU-Accelerated Research Platform for AI-RAN (2025)](https://arxiv.org/abs/2505.15848) — OAI integration and real-time neural-receiver demonstration.

- [Popa et al.: Over-the-Air Performance Evaluation of an Open-Source Private 5G SA Network for B5G Experimentation (2026)](https://doi.org/10.3390/s26175355) — controlled OTA evaluation of a private 5G SA network.

### SDR fundamentals and testbed hardware

- [PySDR: IQ Sampling](https://pysdr.org/content/sampling) — complex samples, amplitude and phase, sampling, and RF downconversion.

- [PuZhi P151Q](https://www.puzhi.com/detail/545.html) — manufacturer specifications for the four-AD9361, eight-channel SDR.

- [Analog Devices AD9361](https://www.analog.com/en/products/ad9361.html) — transceiver architecture, converters, bandwidth, filtering and gain control; includes the datasheet.

- [NVIDIA DGX Spark hardware overview](https://docs.nvidia.com/dgx/dgx-spark/hardware.html) — host architecture, memory and networking.

### Open-source 5G networks and commercial UEs

- [OpenAirInterface RAN](https://openairinterface.org/ran/) — the open-source radio access network stack.

- [OpenAirInterface Core Network](https://openairinterface.org/core-network/) — 5G core functions and project resources.

- [OAI documentation overview](https://github.com/openairinterface/openairinterface5g/blob/develop/doc/README.md) — entry point for build instructions, radio interfaces, simulators and design documents.

- [OAI 5G SA tutorial with a commercial UE](https://github.com/openairinterface/openairinterface5g/blob/develop/doc/NR_SA_Tutorial_COTS_UE.md) — an end-to-end example using OAI gNB, OAI Core and a commercial modem.

- [OAI F1 split design](https://github.com/openairinterface/openairinterface5g/blob/develop/doc/F1AP/F1-design.md) — CU/DU responsibilities and interfaces.

- [OAI gNB L1 processing overview](https://github.com/openairinterface/openairinterface5g/blob/develop/doc/SW-archi-graph.md) — radio reception, PHY jobs and thread coordination.

- [OAI 5G Core integration repository](https://github.com/openairinterface/oai-cn5g-fed) — core deployment resources and component integration.

- [OAI AMF](https://github.com/openairinterface/oai-cn5g-amf), [SMF](https://github.com/openairinterface/oai-cn5g-smf) and [UPF](https://github.com/openairinterface/oai-cn5g-upf) — source repositories for access management, session management and user-plane forwarding.

- [srsRAN Project documentation](https://docs.srsran.com/projects/project/en/latest/) — an alternative open-source 5G RAN and its architecture.

- [Sionna Research Kit](https://nvlabs.github.io/sionna/rk/index.html) — real-time 5G experiments, platform setup and signal-processing tutorials.

- [Sionna RK: Quectel Modem Setup](https://nvlabs.github.io/sionna/rk/setup/quectel.html) and [srsRAN: COTS UEs](https://docs.srsran.com/projects/project/en/latest/knowledge_base/source/cots_ues/source/index.html) — practical background on connecting commercial modems to research networks.

### 5G waveforms, coding and physical-layer processing

- [3GPP TS 38.211, Release 17, v17.9.0](https://www.etsi.org/deliver/etsi_ts/138200_138299/138211/17.09.00_60/ts_138211v170900p.pdf) — physical channels, modulation, OFDM and reference-signal definitions.

- [3GPP TS 38.214, Release 17, v17.12.0](https://www.etsi.org/deliver/etsi_ts/138200_138299/138214/17.12.00_60/ts_138214v171200p.pdf) — physical-layer data procedures, modulation and coding selection, layers and channel-state reporting.

- [Cisek and Zieliński: Prototyping Software Transceiver for the 5G NR PUSCH](https://arxiv.org/abs/1908.04376) — a tutorial covering synchronization, LDPC coding, channel estimation, equalization and soft demodulation.

### Channel estimation, DM-RS and MIMO detection

- [MathWorks: Generate Data for AI-Based 5G MIMO Channel Estimation](https://www.mathworks.com/help/5g/ug/generate-data-for-ai-based-5g-mimo-channel-estimation.html) — DM-RS placement, effective MIMO channels and practical estimator inputs.

- [Sionna: OFDM channel-estimation implementations](https://nvlabs.github.io/sionna/_modules/sionna/phy/ofdm/channel_estimation.html) — least-squares estimation, interpolation and estimation uncertainty.

- [Sionna: OFDM MIMO equalization implementations](https://nvlabs.github.io/sionna/_modules/sionna/phy/ofdm/equalization.html) — channel matrices, noise and interference, stream separation and soft-symbol estimates.

### Timing, multichannel synchronization and phase calibration

- [Analog Devices: Synchronizing multiple AD9361 devices](https://wiki.analog.com/resources/eval/user-guides/ad-fmcomms5-ebz/multi-chip-sync) — multichip sample synchronization and RF phase alignment using the FMCOMMS5 reference platform.

- [UHD: Device Synchronization](https://files.ettus.com/manual/page_sync.html) — frequency references, PPS, sample time and channel-phase alignment on USRP hardware.

- [UHD: Timed Commands](https://files.ettus.com/manual/page_timedcmds.html) — timestamped streaming and command scheduling.

These synchronization guides explain the underlying concepts on their documented hardware; P151Q behavior depends on its FPGA firmware and integration.

### Real-time execution and experiment measurements

- [Linux kernel: Real-time preemption](https://www.kernel.org/doc/html/latest/core-api/real-time/index.html) — scheduling, priority inheritance and interrupt handling.

- [ESnet: iperf3 manual](https://software.es.net/iperf/invoking.html) — TCP/UDP throughput, parallel streams, test duration and reporting.

- [Sionna RK: Connect & Test Performance](https://nvlabs.github.io/sionna/rk/setup/perf_test.html) — end-to-end connectivity and throughput testing with a commercial UE.

These public references provide technical background and methodology. The numerical results in this article are measurements from the testbed described above.

---

The author's original material is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The credited OpenAirInterface illustration is third-party material and is excluded from that license; see [LICENSE.md](LICENSE.md).
