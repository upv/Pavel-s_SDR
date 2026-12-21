# WirelessNN PUSCH on ANTSDR E316

This project provides a 5G NR PUSCH receiver and a test transmitter for the
ANTSDR E316 (AD9361, Pluto v0.39 firmware). The waveform matches the one modeled
in [WirelessNN](https://github.com/upv/WirelessNN): 68 PRBs at 30 kHz subcarrier
spacing (816 subcarriers, 24.48 MHz occupied bandwidth), a 1024-point FFT,
30.72 MS/s, 14 OFDM symbols, Type 1 DMRS in symbols 2 and 11, and LDPC.
WirelessNN presets supply the MCS for QPSK, 16-QAM, or 64-QAM. The receiver uses
WirelessNN's channel estimators, equalizer, and decoder, including the
`PuschRx` options `ls_lin`, `ls_soft_window`, and `lmmse`.

```text
Frame at 30.72 MS/s: [slot: 14 × (89 + 1024) = 15,582 samples]
                   + [guard: 2,466 zero samples]
                   = 18,048 samples (about 587 µs)
```

The guard gives the receiver a noise-only measurement window and aligns the
frame length to a multiple of 16 samples for DMA.

## Quick start

Run from the repository root using the WirelessNN virtual environment
(Sionna 2.x and PyTorch). Adjust `PY` to point to your interpreter.

```bash
PY=~/Sources/WirelessNN/.venv/bin/python
$PY -m pytest nr_pusch_e316/tests
$PY -m nr_pusch_e316.selftest  # AD9361 digital loopback; no RF transmission
$PY -m nr_pusch_e316.rx_pusch --sim --snr 15 --cfo 4000
$PY -m nr_pusch_e316.rx_pusch --file cap.npy --rx-ant 2  # Offline
```

Run an RF test only on an authorized setup. The following test commands use TX1
for cyclic transmission and RX1 for four captures (seven frames per capture):

```bash
$PY -m nr_pusch_e316.tx_pusch --freq 3.5e9 --atten 30 --seconds 120
$PY -m nr_pusch_e316.rx_pusch --freq 3.5e9 --gain auto --captures 4
```

Set the same `--mod`, `--prb`, and `--seed` on both sides. The receiver
reconstructs the known transport block from the seed and uses it to measure
BER, BLER, and EVM. `--rx-ant 2` selects RX1 and RX2 (2R2T); channel
estimation and LMMSE processing use both receive paths.

## Receiver pipeline

1. **Frame detection:** correlate the capture with the time-domain DMRS symbol.
   The detector sums the magnitudes of four 256-sample partial correlations and
   normalizes by local energy. The design tolerates CFO up to ±60 kHz.
2. **Timing ambiguity and fractional CFO:** use the cyclic-prefix metric across
   all 14 slot symbols to resolve the ±512-sample ambiguity from the Type 1 DMRS
   comb and estimate fractional CFO.
3. **Integer CFO:** infer the offset in 30 kHz steps from the phase drift across
   the partial correlations.
4. **Noise and SNR:** estimate noise power in the guard interval after the slot.
   The SNR estimate is ⟨|ĥ|²⟩/N₀.
5. **OFDM demodulation:** Sionna's `OFDMDemodulator` places the FFT window
   `--ta` samples into the cyclic prefix and compensates the resulting linear
   phase through `l_min`.
6. **WirelessNN processing:** DMRS-based channel estimation, LMMSE
   equalization, soft demapping, and LDPC decoding.

See [receiver.py](receiver.py) and [sync.py](sync.py).

## Hardware notes

[sdr.py](sdr.py) uses libiio 0.26 (Homebrew on arm64) through the Python
`iio.py` bindings. Set `PYLIBIIO_PY` to the bindings file if needed; the
documented fallback location is `~/.local/lib/python3*/site-packages/iio.py`.

After a retune, `capture()` discards the first four RX buffers, which can hold
stale samples. The LO may remain in powerdown after using SoapySDR; the code
clears that state. Destroy the buffer before destroying the context.
30.72 MS/s is the AD9361's upper sample-rate limit in 2R2T mode. The USB NCM
link (100 Mbit/s) cannot sustain continuous capture at this rate. The receiver
uses bursts of 2¹⁷ samples, enough for seven complete frames per capture.

## Reported results

- **Synthetic regression tests:** QPSK, 68 PRBs, a four-path channel, and CFO
  of 0, +3, and −41 kHz at 25, 20, and 15 dB SNR, respectively. No bit errors,
  exact timing, and CFO estimation error within 300 Hz.
- **AD9361 digital loopback, 14 October 2026:** seven slots in one capture,
  no bit errors, −52 dB EVM, and an 18,048-sample frame period.
- **Over the air:** the TX1-to-RX1 commands above are a test procedure, not a
  reported OTA result. The digital loopback result does not validate an
  over-the-air link.
