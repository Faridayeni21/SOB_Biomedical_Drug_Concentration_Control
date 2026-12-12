"""Student CLI: only student_controllers.py is an editable implementation file."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from plants import SPECS
from experiment import train, rollout, aggregate, EVALUATION_SCENARIOS

HERE = Path(__file__).resolve().parent


def verify_integrity():
    manifest = HERE/"locked_files.json"
    if not manifest.exists():
        raise RuntimeError("Missing locked_files.json; use the original release package")
    for name, expected in json.loads(manifest.read_text()).items():
        actual = hashlib.sha256((HERE/name).read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"Protected file changed: {name}. Restore the release copy.")


def save_report(records, traces, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    keys = list(records[0])
    with (output/"metrics.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, keys, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    summary = aggregate(records)
    (output/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")
    with (output/"summary.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,list(summary[0]),lineterminator="\n")
        writer.writeheader(); writer.writerows(summary)
    per_seed=[]
    for seed in dict.fromkeys(r["training_seed"] for r in records):
        per_seed.extend(dict(training_seed=seed,**row) for row in
                        aggregate([r for r in records if r["training_seed"]==seed]))
    with (output/"per-training-seed.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,list(per_seed[0]),lineterminator="\n")
        writer.writeheader(); writer.writerows(per_seed)
    lines=["# Controller comparison","",
           "Completed-run means and descriptive SD only; Q runs are nested across training and environment seeds.",
           "Always inspect failed_runs and per-training-seed.csv. No statistical independence or safety guarantee is claimed.","",
           "| Scenario | Controller | Runs | Failed | RMSE mean +/- SD | Unsafe fraction mean | Input energy mean |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    def number(value):
        return "n/a" if value is None else f"{value:.4f}"
    for row in summary:
        lines.append(f"| {row['scenario']} | {row['controller']} | {row['n_runs']} | {row['failed_runs']} | "
            f"{number(row['RMSE_mean_completed'])} +/- {number(row['RMSE_std_completed'])} | "
            f"{number(row['safety_violation_fraction_mean_completed'])} | {number(row['control_energy_mean_completed'])} |")
    (output/"comparison.md").write_text("\n".join(lines)+"\n")
    for (plant, scenario), controllers in traces.items():
        spec = SPECS[plant]
        adaptive = next((r for r in controllers.values()
                         if r and r[0].get("gain_estimate") is not None), None)
        count = 3 if adaptive else 2
        fig, axes = plt.subplots(count,1,figsize=(10,3*count),sharex=True)
        for label, rows in controllers.items():
            if not rows:
                continue
            axes[0].plot([r["time"] for r in rows], [r["y"] for r in rows], label=label)
            axes[1].step([r["time"] for r in rows], [r["action"] for r in rows], where="post", label=label)
        rows = next((r for r in controllers.values() if r), [])
        if rows:
            axes[0].step([r["time"] for r in rows], [r["reference"] for r in rows],
                         where="post",color="black",ls="--",label="reference")
        axes[0].axhspan(spec.safety_low, spec.safety_high, color="#dcece0",alpha=.35)
        axes[0].set(ylabel="True normalized output", title=f"{plant}: {scenario}")
        axes[1].set(ylabel="Applied input")
        if adaptive:
            times=[r["time"] for r in adaptive]
            axes[2].plot(times,[r["gain_estimate"] for r in adaptive],label="online estimate")
            axes[2].plot(times,[spec.gain*r["gain_factor"]*r["fatigue"] for r in adaptive],
                         ls="--",label="effective gain (evaluation only)")
            axes[2].set(ylabel="Gain"); axes[2].legend()
        axes[-1].set(xlabel="Normalized time")
        axes[0].legend(ncol=2)
        fig.tight_layout()
        fig.savefig(output/f"{plant}-{scenario}.png", dpi=150)
        plt.close(fig)


def run_comparison(plant, registry, names, episodes, training_seeds, test_seeds,
                   output, mode="final-suite"):
    """Run baselines once, and Q once per training seed, with common test draws."""
    records,traces,learning,q_traces=[],{},{},{}
    for name in names:
        repeats = training_seeds if name=="qlearning" else [None]
        for training_seed in repeats:
            controller=registry[name](SPECS[plant],seed=training_seed or 0)
            label=name if training_seed is None else f"{name}-seed{training_seed}"
            if name=="qlearning":
                learning[label]=train(controller,plant,episodes,training_seed)
            table=getattr(controller,"Q",None)
            frozen=table.copy() if name=="qlearning" and isinstance(table,np.ndarray) else None
            for scenario in EVALUATION_SCENARIOS:
                for seed in test_seeds:
                    result,rows=rollout(controller,plant,scenario,seed)
                    records.append(dict(plant=plant,controller=name,scenario=scenario,
                        seed=seed,training_seed=training_seed,**result))
                    if seed==test_seeds[0]:
                        if training_seed in (None,training_seeds[0]):
                            traces.setdefault((plant,scenario),{})[name]=rows
                        if name=="qlearning":
                            q_traces.setdefault(scenario,{})[training_seed]=rows
            if frozen is not None and not np.array_equal(frozen,controller.Q):
                raise RuntimeError("Q changed during evaluation; restore the supplied freeze guards")
    save_report(records,traces,output)
    output=Path(output)
    if learning:
        (output/"training-returns.json").write_text(json.dumps(learning,indent=2)+"\n")
        fig,ax=plt.subplots(figsize=(9,4))
        for label,values in learning.items():
            ax.plot(values,label=label,alpha=.7)
        ax.set(xlabel="Training episode",ylabel="Return",title="Training only, not test performance")
        ax.legend();fig.tight_layout();fig.savefig(output/"training-returns.png",dpi=150)
        plt.close(fig)
    for scenario,tables in q_traces.items():
        fig,ax=plt.subplots(figsize=(9,4))
        for seed,rows in tables.items():
            ax.plot([r["time"] for r in rows],[r["y"] for r in rows],label=f"Q training seed {seed}")
        rows=next((rows for rows in tables.values() if rows),[])
        if rows:
            ax.step([r["time"] for r in rows],[r["reference"] for r in rows],
                    where="post",color="black",ls="--",label="reference")
        spec=SPECS[plant]
        ax.axhspan(spec.safety_low,spec.safety_high,color="#dcece0",alpha=.35)
        ax.set(xlabel="Normalized time",ylabel="True output",
               title=f"{plant}: {scenario}; same test seed {test_seeds[0]}")
        ax.legend();fig.tight_layout();fig.savefig(output/f"{plant}-{scenario}-q-seeds.png",dpi=150)
        plt.close(fig)
    metadata=dict(mode=mode,plant=plant,episodes_per_training_seed=episodes,
        training_seeds=training_seeds if "qlearning" in names else [],
        evaluation_seeds=test_seeds,scenarios=list(EVALUATION_SCENARIOS),
        n_evaluation_runs=len(records),failed_runs=sum(r["failed"] for r in records),
        complete_final_protocol=bool(mode=="final-suite" and
            set(names)=={"classical","qlearning","adaptive"} and episodes>=300 and
            training_seeds==[11,22,33] and test_seeds==list(range(10000,10005))),
        notes=["False complete_final_protocol means a wiring/development/smoke run, not a full submission.",
               "Correct execution does not imply successful control or safety."])
    (output/"run-metadata.json").write_text(json.dumps(metadata,indent=2)+"\n")
    print(f"Saved {len(records)} evaluation runs to {output}")
    print("Read comparison.md, per-training-seed.csv, and run-metadata.json.")
    if not metadata["complete_final_protocol"]:
        print("This is NOT a complete final-project evaluation.")
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plant", choices=list(SPECS), default="drug")
    parser.add_argument("--controllers", default=None,
                        help="demo, classical, qlearning, adaptive; comma-separated or all")
    parser.add_argument("--episodes", type=int, default=300)
    parser.add_argument("--training-seed", type=int, default=None)
    parser.add_argument("--seeds", type=int, nargs="+", default=None)
    parser.add_argument("--suite",action="store_true",help="All three methods, three Q training seeds, fixed 125-run final protocol")
    parser.add_argument("--development",action="store_true",help="Use held-out development seeds 9001/9002, not final tests")
    parser.add_argument("--output", default="results/student")
    args = parser.parse_args()
    verify_integrity()
    from student_controllers import (DemoP, ClassicalController,
                                    QLearningController, AdaptiveController)
    registry = dict(demo=DemoP, classical=ClassicalController,
                    qlearning=QLearningController, adaptive=AdaptiveController)
    selection=args.controllers or ("all" if args.suite else "demo")
    names = ["classical","qlearning","adaptive"] if selection=="all" else selection.split(",")
    if any(name not in registry for name in names):
        parser.error("Unknown controller name")
    if args.episodes < 1:
        parser.error("--episodes must be positive")
    if len(set(names))!=len(names):
        parser.error("Do not repeat controller names")
    if args.suite:
        if args.development or args.seeds is not None or args.training_seed is not None:
            parser.error("--suite fixes the seed protocol; do not combine it with development or seed overrides")
        train_seeds,seeds,mode=[11,22,33],list(range(10000,10005)),"final-suite"
    else:
        train_seeds=[args.training_seed if args.training_seed is not None else 11]
        seeds=args.seeds or ([9001,9002] if args.development else list(range(10000,10005)))
        mode="development" if args.development else "single-training-seed"
        if args.development and any(not 9000<=seed<10000 for seed in seeds):
            parser.error("Development seeds must be 9000-9999")
        if not args.development and any(seed<10000 for seed in seeds):
            parser.error("Final evaluation seeds must be >=10000; use --development for the lab")
    if len(set(seeds))!=len(seeds):
        parser.error("Do not duplicate evaluation seeds")
    run_comparison(args.plant,registry,names,args.episodes,train_seeds,seeds,args.output,mode)


if __name__=="__main__":
    try:
        main()
    except NotImplementedError as exc:
        raise SystemExit(f"Controller TODO: {exc}\nEdit student_controllers.py, not the plant.")
