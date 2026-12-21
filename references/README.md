# Reading and evidence

## Teaching reference

Olivier Ezratty (2026), [*Understanding Quantum Technologies*, ninth edition](https://www.oezratty.net/wordpress/2026/understanding-quantum-technologies-2026/). Page numbers below refer to the printed A4 edition. Use chapter headings if pagination differs.

| Question for the workshop | Where to read |
| --- | --- |
| What can we observe? | Superposition, p. 131 |
| How do we keep a long calculation alive? | Fault-tolerant quantum computing, p. 324 and FTQC resource estimations, p. 335 |
| What must happen before the first shot? | Data encoding, p. 971 |
| Why count calls separately from time? | Quantum Amplitude Estimation, p. 990 and Theoretical vs practical speedups, p. 1090 |
| Why does a circuit change across devices? | Compilers, transpilers and optimizers, p. 1122 |
| Which financial product was studied? | Financial services, pp. 1285–1290, especially the derivative pricing discussion on p. 1288 |

All teaching graphics are generated locally from original examples. No book, article or third-party figure is distributed. Earlier background reading remains available in the author's [seventh edition (2024)](https://www.oezratty.net/wordpress/2024/understanding-quantum-technologies-2024/).

## Pricing and inference

- Northwestern University, Kellogg School of Management (2004), [Black–Scholes lecture notes](https://www.kellogg.northwestern.edu/faculty/hagerty/ftp/D65/lecture/Fall2004/Black_Scholes_revisedFall2004.pdf). Reference for the non-dividend call formula.
- N. Stamatopoulos et al. (2020), [Option Pricing using Quantum Computers](https://doi.org/10.22331/q-2020-07-06-291), *Quantum* 4, 291. Payoff encoding and estimation. The four tickets here are an independent teaching example.
- S. Chakrabarti et al. (2021), [A Threshold for Quantum Advantage in Derivative Pricing](https://doi.org/10.22331/q-2021-06-01-463), *Quantum* 5, 463. Explores resource requirements for more complex contracts. Its estimates cannot be transferred to this call.
- S. Woerner and D. J. Egger (2019), [Quantum risk analysis](https://doi.org/10.1038/s41534-019-0130-6), *npj Quantum Information* 5, 15. Related work on risk.
- G. Brassard, P. Høyer, M. Mosca and A. Tapp (2000 preprint), [Quantum Amplitude Amplification and Estimation](https://arxiv.org/abs/quant-ph/0005055), Theorem 12. Source for the ideal canonical comparison.
- Y. Suzuki et al. (2019 preprint), [Amplitude estimation without phase estimation](https://arxiv.org/abs/1904.10246). Likelihood fitting with multiple amplification powers. The short schedule and numerical search here are classroom choices.
- W. Hoeffding (1963), [Probability Inequalities for Sums of Bounded Random Variables](https://www.cs.rpi.edu/academics/courses/spring06/random/hoefding.pdf), *JASA* 58, 13–30. Bounded independent samples in the crossover exercise.

## Machines and logical operations

- IBM Quantum, [Qiskit 2.1 transpiler](https://eu-de.quantum.cloud.ibm.com/docs/en/api/qiskit/2.1/transpiler) and [fake provider](https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/fake-provider). The lab reads FakeManilaV2 and FakeLimaV2 and estimates their scheduled instruction lengths from snapshot data.
- IQM, [IQM Client fake backends](https://docs.iqm.tech/iqm-client/api/iqm.qiskit_iqm.fake_backends.html). The lab uses IQMFakeAdonis and IQMFakeApollo. Target gate and link data come directly from the installed SDK. Maps show adjacency, not physical coordinates.
- A. G. Fowler et al. (2012), [Surface codes: Towards practical large-scale quantum computation](https://arxiv.org/abs/1208.0928). Background for protected qubits. The patch budget, fault curve, factory rates and cost sliders in this workshop are explicit teaching assumptions, not results from this paper.
- P. Selinger (2012 preprint), [Quantum circuits of T-depth one](https://arxiv.org/abs/1210.0974). Background on trading space for T-depth. We use Qiskit's exact seven-T decomposition of a double-controlled flip without extra workspace. Tests compare all five synthesized operators with their unsynthesized versions up to global phase.
