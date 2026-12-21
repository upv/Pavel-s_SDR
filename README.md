# Pavel's SDR Lab

## Publications

**[Research website](https://upv.github.io/Pavel-s_SDR/)** · [Zenodo community](https://zenodo.org/communities/wireless-intelligence-lab/) · [ORCID](https://orcid.org/0009-0008-0633-9570) · [Publication source files](publications/5g-testbed-part-1/)

- **[An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation](https://upv.github.io/Pavel-s_SDR/publications/5g-testbed-part-1/)** — Part I of a series, by Pavel Uydanov. Includes the full article, experimental results, figures, references and the published PDF. [Zenodo / DOI](https://doi.org/10.5281/zenodo.25275614).

## Archived research software

- **Pavel's SDR Lab v0.1.0** — software-only synchronization and E316 research tools. [GitHub release](https://github.com/upv/Pavel-s_SDR/releases/tag/v0.1.0) · [DOI: 10.5281/zenodo.25297987](https://doi.org/10.5281/zenodo.25297987).
- **[WirelessNN](https://github.com/upv/WirelessNN) v0.1.0** — 5G NR receiver simulation and channel estimation. [GitHub release](https://github.com/upv/WirelessNN/releases/tag/v0.1.0) · [DOI: 10.5281/zenodo.25297948](https://doi.org/10.5281/zenodo.25297948).
- **[SVD Lab](https://github.com/upv/Pavel-s_SVD) v0.3.0** — matrix factorization benchmarks. [GitHub release](https://github.com/upv/Pavel-s_SVD/releases/tag/v0.3.0) · [DOI: 10.5281/zenodo.25297972](https://doi.org/10.5281/zenodo.25297972).

The SDR software DOI is distinct from the technical report DOI above.

Эксперименты с SDR-платами: ADALM-Pluto, ANTSDR E310/E316, USRP B210, KrakenSDR,
Orange Pi AI Pro (Ascend). Синхронизация по последовательностям Задова–Чу,
оценка STO/CFO, OFDM, приём 5G NR PUSCH.

| Папка | Что внутри |
|---|---|
| [`nr_pusch_e316/`](nr_pusch_e316/README.md) | 5G NR PUSCH test transmitter and receiver for ANTSDR E316, based on WirelessNN |
| [`Code_TT/`](Code_TT) | Задачи по синхронизации: корреляция ZC (`zc_rs.py`), оценка STO и CFO по CP (`zc_part2.py`) |
| [`tests/`](tests) | Тесты pytest для `Code_TT` |
| [`archive/`](archive) | Ранние скрипты и ноутбуки (Pluto, E310, Kraken, Ascend, GNU Radio), записи сигналов |

## Запуск тестов

```
pip install -r Code_TT/requirements.txt
pytest -v tests
```

## Лицензия

MIT, см. [LICENSE](LICENSE).

The report in [publications/5g-testbed-part-1](publications/5g-testbed-part-1/LICENSE.md) has a separate CC BY 4.0 license, with a stated exception for the credited third-party illustration.

