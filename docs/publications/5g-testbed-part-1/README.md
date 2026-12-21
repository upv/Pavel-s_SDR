# An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation

*Part I of a series on building and using a multichannel 5G research testbed.*

**Pavel Uydanov** · [ORCID 0009-0008-0633-9570](https://orcid.org/0009-0008-0633-9570)  
Version 1.0 · December 16, 2026 · Technical report PSDR-TR-2026-001

**[Read the article](article.md)** · **[Download the revised PDF](psdr-tr-2026-001.pdf)** · **[Zenodo / DOI](https://doi.org/10.5281/zenodo.25275614)**

This report introduces an eight-channel 5G SDR testbed built with a PuZhi P151Q radio, NVIDIA Spark, OpenAirInterface and commercial UEs. It explains the signal-processing chain and the role of channel estimation, then presents transport, live-traffic, phase-calibration and multi-user experiments with their configurations and limitations.

Editorial update, December 21, 2026. The report number, abstract and references have been revised. The original measurements and archived PDF are unchanged.

## Reported results

| Experiment | Observation | Conditions and scope |
| --- | --- | --- |
| Eight-channel transport | No recorded transport errors | 8 TX + 8 RX at 30.72 MS/s per channel for 30 minutes |
| Conducted downlink | 192 Mbit/s UDP; UE-reported RI 4 | Four TX paths, 200 Mbit/s offered load, 20 s test; RI alone does not establish four layers on every transport block |
| Relative TX phase calibration | 0.038–0.214° residual RMS | Seven paths relative to TX0; held-out 20 s conducted capture in one RF session with Walsh averaging |
| Multi-user acquisition | Two overlapping two-layer uplinks across eight RX branches | 15 short scenarios; 14 passed reconstruction checks and one remained a diagnostic failure |

The article also reports TCP and over-the-air measurements and transport-event counters. The calibration result characterizes relative phase stability under the stated conditions; it does not establish over-the-air array gain or eight spatial layers. This opening report provides the baseline for later studies of calibration, channel estimation, multi-user reception and real-time processing.

## Contents

- [Full article and topic-organized references](article.md)
- [Version 1.0 PDF](eight-channel-5g-testbed.pdf), identical to the file published on Zenodo
- [Figures](assets/), including the credited official OpenAirInterface illustration
- [BibTeX citation](CITATION.bib) and [CSL-JSON citation](citation.json)
- [Publication license and third-party notice](LICENSE.md)
- [SHA-256 checksums](SHA256SUMS)

This publication contains the report and its figures. Raw I/Q captures, primary logs and a frozen executable reproduction package are not included.

## Citation

Uydanov, P. (2026). *An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation* (Technical report PSDR-TR-2026-001). Pavel’s SDR Lab. Zenodo, version 1.0. https://doi.org/10.5281/zenodo.25275614

```bibtex
@techreport{uydanov2026eightchannel,
  author = {Uydanov, Pavel},
  title = {{An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation}},
  year = {2026},
  institution = {Pavel's SDR Lab},
  number = {PSDR-TR-2026-001},
  month = dec,
  doi = {10.5281/zenodo.25275614},
  url = {https://doi.org/10.5281/zenodo.25275614},
  note = {Part I. Version 1.0 archived on Zenodo}
}
```

## License

The author's original material is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The credited OpenAirInterface illustration is third-party material and is excluded from that license; see [LICENSE.md](LICENSE.md). This publication has its own license; the repository's existing code license remains in [the root LICENSE file](../../LICENSE).
