"""Original workshop graphics. Every panel also renders without a widget front end."""

from io import BytesIO

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from IPython.display import display, Image, clear_output
from pricing import (
    K,
    DF,
    TERM,
    RATE,
    VOL,
    SPOT,
    SEED,
    POWERS,
    SHOTS,
    payoff,
    stock,
    monte,
    black_scholes,
    data,
    run,
    workload,
    basic,
    metrics,
    ticket,
    experiment,
)
import costs

INK, BLUE, GREEN, GOLD, GREY = "#14284a", "#4359c8", "#00796d", "#cc571d", "#e4ebf6"
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": GREY,
        "axes.labelcolor": INK,
        "axes.titleweight": "bold",
        "axes.titlecolor": INK,
        "text.color": INK,
        "axes.titlelocation": "left",
        "axes.titlepad": 13,
        "figure.dpi": 105,
    }
)
controls = {}


def canvas(title, n=2, height=3.6):
    f, axes = plt.subplots(
        1, n, figsize=(10.8, height), layout="constrained", squeeze=False
    )
    f.suptitle(title, x=0.01, ha="left", weight="bold", color=BLUE, fontsize=14)
    for ax in axes[0]:
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GREY)
    return axes[0]


def show():
    buf = BytesIO()
    plt.gcf().savefig(buf, format="png", facecolor="white")
    plt.close()
    display(Image(data=buf.getvalue(), width=1000))


def lab(fn, **choices):
    """The first option is the default. Keep a plain PNG in the initial output."""
    try:
        import ipywidgets as w
    except ImportError:
        fn(**{k: v[0] for k, v in choices.items()})
        return
    items = {
        k: w.Dropdown(
            description=k.replace("_", " "),
            options=v,
            style={"description_width": "initial"},
            layout=w.Layout(width="225px"),
        )
        for k, v in choices.items()
    }

    def redraw(change=None):
        with out:
            clear_output(wait=True)
            fn(**{k: c.value for k, c in items.items()})

    box = w.Box(
        list(items.values()), layout=w.Layout(display="flex", flex_flow="row wrap")
    )
    out = w.Output()
    display(box, out)
    print("Starting view below • selections update above this line.")
    controls[fn.__name__] = items
    for c in items.values():
        c.observe(redraw, names="value")
    fn(**{k: c.value for k, c in items.items()})


def strip(labels):
    (ax,) = canvas("   →   ".join([x[0] for x in labels]), 1, 1.55)
    ax.axis("off")
    for i, (_, detail) in enumerate(labels):
        x = i / len(labels)
        ax.add_patch(
            FancyBboxPatch(
                (x + 0.01, 0.12),
                1 / len(labels) - 0.02,
                0.76,
                boxstyle="round,pad=0.005,rounding_size=0.03",
                facecolor=[INK, BLUE, GREEN, INK, BLUE][i],
                edgecolor="none",
            )
        )
        ax.text(
            x + 0.5 / len(labels),
            0.5,
            detail,
            ha="center",
            va="center",
            color="white",
            weight="bold",
        )
    show()


def contract(strike=100):
    a, b = canvas("01    /    Today you buy a choice. In three months you decide.")
    for end, colour in zip([90, 100, 120], [BLUE, INK, GREEN]):
        t = np.linspace(0, 3, 61)
        path = (
            SPOT
            + (end - SPOT) * t / 3
            + np.sin(t * np.pi / 3) * np.sin(t * end / 8) * 3
        )
        a.plot(t, path, color=colour, lw=2)
        a.text(3.08, end, f"€{end}", va="center", color=colour)
    a.set(
        title="Three illustrative paths • stock (€)",
        xticks=[0, 1, 2, 3],
        xticklabels=["Today", "Month 1", "Month 2", "Decision"],
        xlim=(-0.1, 3.55),
        ylim=(85, 126),
    )
    x = np.arange(75, 136)
    b.plot(x, payoff(x, strike), lw=3, color=BLUE)
    b.axvline(strike, color=GOLD, ls="--")
    for s in [90, 100, 120]:
        y = payoff(s, strike)
        b.scatter(s, y, s=80, color=GREEN, zorder=3)
        b.text(s, y + 2, f"€{y:.0f}", ha="center")
    b.set(
        title=f"Payoff (€)  •  strike €{strike}",
        xlabel="Final stock price (€)",
        ylim=(-2, 50),
    )
    show()


def distribution():
    a, b = canvas("02    /    Four equally likely tickets • strike €100", height=3)
    for ax, vals, title, unit in [
        (a, [25, 50, 25], "Chance of each price", "%"),
        (b, [0, 0, 5], "Contribution to the average (€)", ""),
    ]:
        bars = ax.bar(
            ["€90", "€100", "€120"], vals, color=[BLUE, BLUE, GREEN], width=0.55
        )
        ax.bar_label(bars, labels=[str(v) + unit for v in vals], padding=4)
        ax.set(title=title, ylim=(0, max(vals) * 1.25))
    show()


def sampling(paths=10000, seed=27):
    s, mean, se, setup, elapsed, cpu = monte(paths, seed)
    ref = black_scholes()
    a, b = canvas(
        f"CPU simulation    /    €{mean:.3f} estimate    •    €{abs(mean-ref):.3f} absolute error"
    )
    x = np.unique(np.geomspace(20, paths, 160).astype(int))
    y = np.cumsum(s)[x - 1] / x
    err = 1.96 * np.sqrt(
        np.maximum(0, (np.cumsum(s * s)[x - 1] - x * y * y) / (x - 1) / x)
    )
    a.fill_between(x, y - err, y + err, color=GREY, label="Approx. 95% interval")
    a.plot(x, y, color=BLUE, lw=2)
    a.axhline(ref, color=GREEN, ls="--", label=f"Formula €{ref:.3f}")
    a.set(xscale="log", title="Running price (€)", xlabel="Samples • ×10 per tick")
    a.legend(frameon=False, fontsize=9)
    b.hist(s, bins=32, color=BLUE)
    b.set(
        title="How often did we get zero?",
        xlabel="Discounted payoff (€)",
        ylabel="Samples",
    )
    show()
    print(
        f"Approx. 95% interval €{mean-1.96*se:.3f} to €{mean+1.96*se:.3f}"
        f"   |   CPU wall time • setup {setup*1000:.3f} ms + sampling and mean {elapsed*1000:.3f} ms"
    )
    print(
        f"Process CPU time for draws, payoff and mean {cpu*1000:.3f} ms • tiny batches may round to zero"
    )


def interference(phase=0, shots=32):
    from qiskit import QuantumCircuit
    from pricing import probability

    q = QuantumCircuit(1)
    q.h(0)
    q.p(np.deg2rad(phase), 0)
    q.h(0)
    p = probability(q)
    outcomes = np.random.default_rng(SEED).random(shots) < p
    a, b = canvas(
        "Interference    /    Split  →  shift one wave  →  recombine", height=3.1
    )
    t = np.linspace(0, 2 * np.pi, 120)
    a.plot(t, np.sin(t), color=BLUE, lw=3, label="Path A")
    a.plot(t, np.sin(t + np.deg2rad(phase)), color=GOLD, ls="--", lw=2, label="Path B")
    a.set(title="Wave analogy • output 0", xticks=[], yticks=[], ylim=(-1.5, 1.5))
    a.legend(ncol=2, frameon=False)
    ids = np.arange(shots)
    b.scatter(ids % 16, -(ids // 16), c=np.where(outcomes, GREEN, BLUE), s=70)
    b.set(
        title=f"P(1) = {p:.0%}    •    {outcomes.sum()} green ones in {shots} shots",
        xticks=[],
        yticks=[],
        xlabel="Blue = 0     /     Green = 1",
    )
    show()


def scaling():
    x = np.array([1, 2, 5, 10, 20, 50, 100])
    (a,) = canvas("Theory    /    Work relative to the starting precision", 1, 3.2)
    for y, c, label in [(x * x, BLUE, "Monte Carlo"), (x, GREEN, "Ideal QAE")]:
        a.loglog(x, y, "o-", color=c, label=label, lw=2)
    a.set(
        xlabel="How many times tighter is the error target?", ylabel="Relative queries"
    )
    a.legend(frameon=False)
    show()
    try:
        import plotly.graph_objects as go

        fig = go.FigureWidget()
        for y, c, label in [(x * x, BLUE, "Monte Carlo"), (x, GREEN, "Ideal QAE")]:
            fig.add_bar(x=[f"{i}×" for i in x], y=y, name=label, marker_color=c)
        fig.update_layout(
            height=240,
            template="plotly_white",
            yaxis_type="log",
            title="Hover to read the work factors • same starting point",
        )
        display(fig)
    except ImportError:
        pass


def estimate(shots=128, seed=27):
    r = run(shots=shots, seed=seed)
    a, b = canvas(
        f'Ideal simulation    /    Fitted price €{r["price"]:.3f}   •   ticket reference €{5*DF:.3f}'
    )
    a.bar(list(map(str, POWERS)), r["hits"] / shots, color=[INK] + [GREEN] * 4)
    a.set(
        title="Fraction of flags reading 1",
        xlabel="Amplification rounds",
        ylim=(0, 1.1),
    )
    u = np.linspace(0, 1, 401)
    for m, c in [(0, INK), (1, GREEN), (4, BLUE)]:
        b.plot(
            u,
            np.sin((2 * m + 1) * np.arcsin(np.sqrt(u))) ** 2,
            color=c,
            label=f"{m} rounds",
        )
    b.axvline(0.25, ls=":", color=GOLD, lw=2)
    b.set(
        title="One result can fit several inputs",
        xlabel="Original probability • dotted = 25%",
    )
    b.legend(fontsize=8, frameon=False)
    show()
    print(
        "Shots, forward preparations, inverse preparations, flag marks:",
        workload(shots),
    )


def wires(ax, q, limit=15):
    ops = [o for o in q.data if o.operation.name != "barrier"]
    active = sorted({q.find_bit(b).index for o in ops for b in o.qubits})
    for j, k in enumerate(active):
        ax.plot([-0.5, limit - 0.5], [j, j], color="#aabbd2", zorder=0)
        ax.text(-0.7, j, f"q{k}", ha="right", va="center")
    for i, op in enumerate(ops[:limit]):
        js = [active.index(q.find_bit(b).index) for b in op.qubits]
        ax.plot([i, i], [min(js), max(js)], color=GREEN, lw=2)
        ax.scatter([i] * len(js), js, s=28, color=GREEN)
        name = op.operation.name
        ax.text(
            i,
            js[-1],
            "M" if name == "measure" else name.upper(),
            ha="center",
            va="center",
            color="white",
            fontsize=8,
            bbox=dict(
                boxstyle="round,pad=.24",
                facecolor=GREEN if len(js) > 1 else BLUE,
                edgecolor="none",
            ),
        )
    ax.set(xlim=(-1.7, limit), ylim=(len(active) - 0.4, -0.6))
    ax.axis("off")


def circuit(rounds=1):
    q = experiment(ticket(), rounds)
    (ax,) = canvas(
        "Ticket circuit    /    Read left to right • dots mark controls • M reads the flag",
        1,
        2.55,
    )
    wires(ax, q, 19)
    show()
    print(
        "First 19 instructions at most. Full circuit in U + CX • active qubits, gates, pairs, depth:",
        metrics(basic(q)),
    )


def encoding(bits=3):
    r = run(bits)
    s, w, cap = r["table"]
    a, b = canvas(
        f"Ideal simulation    /    {len(s)} labels   •   {bits} address qubits + one flag"
    )
    a.bar(s, w, width=np.diff(s).min() * 0.8, color=BLUE)
    a.set(title="Weight at each stock price", xlabel="Representative stock price (€)")
    b.bar(s, payoff(s) / cap, width=np.diff(s).min() * 0.8, color=GREEN)
    b.set(
        title="Chance of 1 given that price",
        xlabel="Stock price (€) • payoff divided by €60",
        ylim=(0, 1),
    )
    show()
    print(
        f'Formula €{black_scholes():.4f}   |   Exact grid €{r["exact"]:.4f}   |   Fitted €{r["price"]:.4f}'
    )
    print(
        "Preparation gates (U + CX):",
        basic(r["a"]).size(),
        "  |  One-round depth:",
        metrics(basic(r["circuits"][1]))[-1],
    )
    print(
        "CPU wall ms • data %.3f  |  build %.2f  |  local simulation %.2f  |  fit %.2f"
        % tuple(1000 * r["times"])
    )
    print("Shots, forward preparations, inverse preparations, flag marks:", workload())


def machines(level=1, focus="IBM Manila"):
    import networkx as nx

    targets = costs.targets()
    results = {name: costs.build(name, level) for name in targets}
    axes = canvas(
        "Compiler targets    /    Links show allowed pairs • direction omitted", 5, 2.65
    )
    for ax, (name, b) in zip(axes, targets.items()):
        g = nx.Graph(list(b.coupling_map.get_edges())) if b else nx.complete_graph(3)
        pos = nx.kamada_kawai_layout(g)
        nx.draw_networkx(
            g,
            pos,
            ax=ax,
            node_size=90 if len(g) > 8 else 240,
            font_size=7,
            font_color="white",
            node_color=GREEN if name == focus else BLUE,
            edge_color=INK,
            width=1.6,
        )
        ax.set_title(name, fontsize=11)
        ax.set_xlabel("  ".join(results[name][-1]).upper())
        ax.grid(False)
        ax.margins(0.18)
    show()
    a, b = canvas(
        f"{focus}   /   Level {level}   •   opening instructions only", 2, 2.6
    )
    for ax, q, title in [
        (a, experiment(ticket(), 1), "Before • abstract gates"),
        (b, results[focus][0], "After • target instructions"),
    ]:
        ax.set_title(title)
        wires(ax, q, 9)
    show()
    axes = canvas(
        "Same one-round circuit    /    Lower bars mean fewer operations or layers",
        3,
        3.2,
    )
    for i, (ax, title) in enumerate(zip(axes, ["Gates", "Two-qubit gates", "Depth"])):
        values = [r[1][i + 1] for r in results.values()]
        bars = ax.barh(
            list(targets),
            values,
            color=[GREEN if k == focus else BLUE for k in targets],
        )
        ax.bar_label(bars, padding=3)
        ax.set(title=title, xlim=(0, max(values) * 1.3))
        if i:
            ax.set_yticklabels([])
        ax.invert_yaxis()
        ax.grid(False)
    show()
    print("Target         Active   Peak SWAPs   CPU compile ms    Snapshot µs / shot")
    for name, (_, metrics_, time, swaps, duration, _) in results.items():
        timing = "unknown" if duration is None else f"{duration*1e6:.2f}"
        print(f"{name:14} {metrics_[0]:5} {swaps:10} {time*1000:15.2f} {timing:20}")


def protection():
    a, b = canvas("Protect the information    /    Spend space and time", 2, 3.2)
    x, y = np.indices((5, 5))
    a.scatter(x, y, s=280, color=BLUE)
    a.scatter(x[:-1, :-1] + 0.5, y[:-1, :-1] + 0.5, marker="s", s=70, color=GREEN)
    a.scatter([2], [2], s=300, marker="x", lw=3, color=GOLD)
    a.set(
        title="One logical patch • sketch",
        xticks=[],
        yticks=[],
        aspect="equal",
        xlabel="Blue data   /   green checks   /   orange fault",
        xlim=(-0.5, 4.5),
        ylim=(-0.5, 4.5),
    )
    for j in range(3):
        b.plot([0, 5], [j, j], color=GREY, lw=3)
    for i, j, gate in [(1, 0, "T"), (1, 1, "T"), (2, 2, "H"), (4, 1, "T")]:
        b.text(
            i,
            j,
            gate,
            ha="center",
            va="center",
            color="white",
            weight="bold",
            bbox=dict(
                boxstyle="round,pad=.65", fc=GREEN if gate == "T" else INK, ec="none"
            ),
        )
    b.set(
        title="Three T gates • two T layers",
        xticks=[1, 4],
        xticklabels=["Layer 1", "Layer 2"],
        yticks=[],
        ylim=(-0.5, 2.5),
        xlabel="Two can start together. The third waits.",
    )
    show()


def synthesis():
    axes = canvas(
        "Exact Clifford + T    /    Whole experiment • 640 serial shots", 4, 2.8
    )
    for j, (ax, title) in enumerate(
        zip(axes, ["All gates", "Depth", "T-count", "T-depth"])
    ):
        vals = [costs.totals(x)[j] for x in (False, True)]
        bars = ax.bar(["Direct", "Rewritten"], vals, color=[BLUE, GREEN], width=0.6)
        ax.bar_label(bars, padding=3)
        ax.set(title=title, ylim=(0, 1.3 * max(vals)))
    show()


def resources(
    error=0.001,
    cycle_us=1,
    failure=0.01,
    throughput=1,
    factories=1,
    rewrite=True,
    copies=1,
):
    r = costs.budget(error, cycle_us, failure, throughput, factories, rewrite, copies)
    a, b = canvas(
        f'Hypothesis   /   Distance {r["distance"]}   •   {r["physical"]:,} physical qubits   •   {r["seconds"]:.3g} s',
        2,
        2.9,
    )
    for ax, labels, values, title in [
        (
            a,
            ["Data", "Factories"],
            np.array([3, r["logical"] - 3]) * 2 * r["distance"] ** 2,
            "Physical qubits",
        ),
        (
            b,
            ["Compute + read", "State supply"],
            np.array([r["compute"], r["supply"]]) * cycle_us * 1e-6,
            "Serial time (seconds)",
        ),
    ]:
        bars = ax.barh(labels, values, color=[BLUE, GREEN], height=0.45)
        ax.set(title=title, xlim=(0, 1.45 * max(values)))
        ax.bar_label(bars, fmt="%.4g", padding=3)
    show()
    print(
        f'3 data patches + {r["logical"]-3} factory patches   |   {2*r["distance"]**2} physical per patch'
    )
    print(
        f'T states {r["count"]:,}   |   serial T-depth {r["td"]:,}   |   modeled fault bound {r["risk"]:.3%}'
    )


def race(
    precision=0.01, rate=10, query=1, encoding=1, efficiency=1, correction=10, setup=0.1
):
    options = (rate, query, encoding, efficiency, correction, setup)
    x = np.geomspace(1, 0.00001, 450)
    c, q = costs.compare(x, *options)
    a, b = canvas(
        "What if?    /    Same ticket mean • at least 95% confidence under stated assumptions",
        2,
        4.1,
    )
    for y, col, name in [(c, BLUE, "Monte Carlo"), (q, GREEN, "Canonical QAE")]:
        a.loglog(x, y.sum(axis=0), color=col, label=name, lw=2)
    a.axvline(precision, color=GOLD, ls=":")
    a.invert_xaxis()
    a.legend(frameon=False)
    a.set(
        title="Total seconds • tighter to the right",
        xlabel="Allowed absolute price error (€)",
    )
    c, q = costs.compare(precision, *options)
    labels = [
        "MC input",
        "MC draws",
        "MC output",
        "Q input",
        "Build",
        "Compile",
        "Encode",
        "Other quantum",
        "Extra protection",
        "Q output",
    ]
    durations = np.r_[c, q]
    b.scatter(
        np.where(durations > 0, durations, np.nan),
        labels,
        color=[BLUE] * 3 + [GREEN] * 7,
        s=60,
    )
    if correction == 1:
        b.text(0.05, "Extra protection", "zero", transform=b.get_yaxis_transform())
    b.set(
        xscale="log",
        title=f"Cost per stage at €{precision:g}",
        xlabel="Seconds • logarithmic scale",
    )
    b.invert_yaxis()
    show()
    n, m, k = costs.bounds(precision)
    print(
        f"MC {n:,.0f} draws • {c.sum():.4g} s    |    QAE {k} trials × {m-1:,.0f} rounds • {q.sum():.4g} s"
    )
    print(
        "Lower modeled time at this target:",
        "Monte Carlo" if c.sum() < q.sum() else "QAE",
    )


def ledger():
    from time import perf_counter

    rng = np.random.default_rng(SEED)
    t0 = perf_counter()
    outcomes = DF * payoff(data()[0])
    t1 = perf_counter()
    samples = rng.choice(outcomes, 10000)
    t2 = perf_counter()
    mean = samples.mean()
    t3 = perf_counter()
    r = run()
    builds = [costs.build("IBM Manila", 1, int(m)) for m in POWERS]
    print("MEASURED  •  local CPU wall times, milliseconds")
    print(
        f"MC 10,000 tickets    data {(t1-t0)*1000:.3f}  draws {(t2-t1)*1000:.3f}  mean {(t3-t2)*1000:.3f}  → €{mean:.3f}"
    )
    print(
        "QAE data %.3f  build %.3f  ideal simulation %.3f  fit %.3f"
        % tuple(1000 * r["times"])
    )
    print(
        f"Separate compile • five Manila circuits {1000*sum(b[2] for b in builds):.2f} ms"
    )
    print(
        f"SNAPSHOT  •  {SHOTS*sum(b[4] for b in builds)*1000:.2f} ms of serial instructions including readout"
    )
    print("Excludes queues, reset and communication. No device ran.")
