"""Run PT10 stages; reports are generated separately from actual artifacts."""
from pathlib import Path
import argparse
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.project import load_config


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=["all", "prepare", "classify", "rules", "cluster", "evaluate"], default="all")
    parser.add_argument("--support", type=float, help="Survey a different support using train/validation only")
    parser.add_argument("--clusters", type=int, help="Demonstrate a fixed cluster count on train profiles")
    args = parser.parse_args()
    config = load_config()
    stages = ["prepare", "classify", "rules", "cluster", "evaluate"] if args.stage == "all" else [args.stage]
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=1):
        for stage in stages:
            print(f"--- {stage} ---", flush=True)
            if stage == "prepare":
                from src.data.preparation import prepare
                prepare(config)
            elif stage == "classify":
                from src.classification.training import train_classifiers
                train_classifiers(config)
            elif stage == "rules":
                from src.association.analysis import analyse_rules
                analyse_rules(config, args.support)
            elif stage == "cluster":
                from src.clustering.analysis import analyse_clusters
                analyse_clusters(config, args.clusters)
            elif stage == "evaluate":
                from src.evaluation.final import evaluate_final
                evaluate_final(config)
