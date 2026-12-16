# Pavel's SDR Lab — research software snapshot

This software-only release contains the maintained SDR synchronization examples and experimental ANTSDR E316 PUSCH tools. It is not a complete implementation of the eight-channel P151Q testbed described in the separate technical report.

**[Research website](https://upv.github.io/Pavel-s_SDR/)** · [Zenodo community](https://zenodo.org/communities/wireless-intelligence-lab/) · [ORCID](https://orcid.org/0009-0008-0633-9570)

## Contents

| Directory | Contents |
| --- | --- |
| [Code_TT/](Code_TT/) | Zadoff–Chu correlation and timing/frequency-offset estimation examples |
| [nr_pusch_e316/](nr_pusch_e316/README.md) | Experimental ANTSDR E316 PUSCH tools that interface with [WirelessNN](https://github.com/upv/WirelessNN) |
| [tests/](tests/) | Automated tests for the synchronization examples |

## Run the synchronization tests

```bash
pip install -r Code_TT/requirements.txt
pytest -v tests
```

The E316 experiments need a compatible WirelessNN environment and, for hardware use, an appropriate SDR setup. Consult the module documentation. The repository's automated synchronization tests do not establish validation of every hardware configuration.

## Research and citation

[An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation](https://doi.org/10.5281/zenodo.25275614) — technical report, published separately.

Cite the software release using [CITATION.cff](CITATION.cff); the report has its own DOI and licensing. Related research: [WirelessNN](https://github.com/upv/WirelessNN) and [SVD Lab](https://github.com/upv/Pavel-s_SVD).

## Archive scope and license

This software snapshot is MIT-licensed; see [LICENSE](LICENSE). The full repository's [main branch](https://github.com/upv/Pavel-s_SDR/tree/main) retains the publication, website, publication-specific license, and earlier research materials. Those files are intentionally outside this software archive.
