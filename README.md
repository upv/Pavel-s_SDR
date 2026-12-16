# Pavel's SDR Lab

## Publications

**[Research website](https://upv.github.io/Pavel-s_SDR/)** · [Zenodo community](https://zenodo.org/communities/wireless-intelligence-lab/) · [ORCID](https://orcid.org/0009-0008-0633-9570) · [Publication source files](publications/5g-testbed-part-1/)

- **[An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation](https://upv.github.io/Pavel-s_SDR/publications/5g-testbed-part-1/)** — Part I of a series, by Pavel Uydanov. Includes the full article, experimental results, figures, references and the published PDF. [Zenodo / DOI](https://doi.org/10.5281/zenodo.25275614).

Related research: [WirelessNN](https://github.com/upv/WirelessNN) (5G NR receiver simulation and channel estimation) · [SVD Lab](https://github.com/upv/Pavel-s_SVD) (matrix factorization benchmarks).

Эксперименты с SDR-платами: ADALM-Pluto, ANTSDR E310/E316, USRP B210, KrakenSDR,
Orange Pi AI Pro (Ascend). Синхронизация по последовательностям Задова–Чу,
оценка STO/CFO, OFDM, приём 5G NR PUSCH.

| Папка | Что внутри |
|---|---|
| [`nr_pusch_e316/`](nr_pusch_e316/README.md) | Приёмник и передатчик 5G NR PUSCH из симулятора WirelessNN для ANTSDR E316 |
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

