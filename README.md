# Pavel's SDR Lab

## Publications

**[Research website](https://upv.github.io/Pavel-s_SDR/)** · [Zenodo community](https://zenodo.org/communities/wireless-intelligence-lab/) · [Pavel Uydanov](https://upv.github.io/) · [ORCID](https://orcid.org/0009-0008-0633-9570) · [Publication source files](publications/5g-testbed-part-1/)

- **[An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation](https://upv.github.io/Pavel-s_SDR/publications/5g-testbed-part-1/)** — Part I of a series, by Pavel Uydanov. Includes the full article, experimental results, figures, references and the published PDF. [Zenodo / DOI](https://doi.org/10.5281/zenodo.25275614).

## Archived research software

- **Pavel's SDR Lab v0.1.0** — software-only synchronization and E316 research tools. [GitHub release](https://github.com/upv/Pavel-s_SDR/releases/tag/v0.1.0) · [DOI: 10.5281/zenodo.25297987](https://doi.org/10.5281/zenodo.25297987).
- **[WirelessNN](https://github.com/upv/WirelessNN) v0.1.0** — 5G NR receiver simulation and channel estimation. [GitHub release](https://github.com/upv/WirelessNN/releases/tag/v0.1.0) · [DOI: 10.5281/zenodo.25297948](https://doi.org/10.5281/zenodo.25297948).
- **[SVD Lab](https://github.com/upv/Pavel-s_SVD) v0.3.0** — matrix factorization benchmarks. [GitHub release](https://github.com/upv/Pavel-s_SVD/releases/tag/v0.3.0) · [DOI: 10.5281/zenodo.25297972](https://doi.org/10.5281/zenodo.25297972).

The SDR software DOI is distinct from the technical report DOI above.

## SDR experiments

This repository covers synchronization with Zadoff–Chu sequences, OFDM timing and frequency offset estimation, and 5G NR PUSCH reception. The experiments use ADALM-Pluto, ANTSDR E310 and E316, USRP B210, KrakenSDR, and Orange Pi AI Pro (Ascend).

| Directory | Contents |
|---|---|
| [`nr_pusch_e316/`](nr_pusch_e316/README.md) | 5G NR PUSCH test transmitter and receiver for ANTSDR E316, based on WirelessNN |
| [`Code_TT/`](Code_TT) | Zadoff–Chu correlation (`zc_rs.py`) and cyclic prefix-based estimation of symbol timing offset (STO) and carrier frequency offset (CFO) (`zc_part2.py`) |
| [`tests/`](tests) | pytest tests for `Code_TT` |
| [`archive/`](archive) | Earlier scripts and notebooks for Pluto, E310, KrakenSDR, Ascend and GNU Radio, plus signal recordings |

## Running the tests

```sh
pip install -r Code_TT/requirements.txt
pytest -v tests
```

## License

The software is available under the [MIT License](LICENSE).

The report in [publications/5g-testbed-part-1](publications/5g-testbed-part-1/LICENSE.md) has a separate CC BY 4.0 license, with a stated exception for the credited third-party illustration.
