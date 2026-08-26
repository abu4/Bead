import argparse
from zturn.api.deps import get_runtime
from zturn.core.models import ResearchTask

def main(argv=None):
    parser = argparse.ArgumentParser(prog="zturn")
    sub = parser.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run", help="run a research task")
    run.add_argument("question")
    status = sub.add_parser("status", help="show runtime status")
    args = parser.parse_args(argv)
    runtime = get_runtime()
    if args.cmd == "run":
        result = runtime.submit(ResearchTask(args.question))
        print(result.answer)
        print(f"score={result.score}")
        print(f"knowledge={','.join(result.knowledge_ids)}")
    elif args.cmd == "status":
        print(runtime.stats.__dict__)

if __name__ == "__main__":
    main()
