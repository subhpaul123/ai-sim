import argparse, os, sys
from src.engine.csa import run

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--persona", default="angry_customer")
    parser.add_argument("--scenario", default="s1_late_delivery_gt3days.json",
                        help="Filename inside src/scenarios/")
    parser.add_argument("--max_turns", type=int, default=8)
    args = parser.parse_args()

    # Resolve working dir so relative imports work when called from project root
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.append(os.path.dirname(here))  # add src/ to path

    result = run(args.persona, args.scenario, max_turns=args.max_turns)
    print("Run ID:      ", result["run_id"])
    print("Log file:    ", result["log"])
    print("Scorecard:   ", result["scorecard"])
    print("Final result:", result["result"])

if __name__ == "__main__":
    # When running: python src/runners/cli_runner.py --persona angry_customer --scenario s1_late_delivery_gt3days.json
    main()
