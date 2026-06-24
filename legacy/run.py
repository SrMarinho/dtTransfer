import argparse
import legacy.factories.mode_factory as mf
from legacy.factories.mode_factory import ModeFactory
from legacy.config.logger.logging import logger
from legacy.config.logger.run_context import set_run_hash


def init_args():
    parser = argparse.ArgumentParser()

    parser.add_argument('--params', nargs='*', default=[], type=str,
                        help='Argumentos no formato +key1 value1 +key2 value2 ...',
                        metavar='+key value', dest='params')

    args = parser.parse_args()

    params = {
        "mode": "cli",
        "process": "regular"
    }

    if args.params:
        for i in range(0, len(args.params), 2):
            if i + 1 < len(args.params):
                params[args.params[i].lstrip('+')] = args.params[i + 1]

    return params


def main():
    params = init_args()
    run_hash = set_run_hash()
    logger.info(f"run={run_hash} table={params.get('table', '-')} process={params.get('process', 'regular')}")

    mode = ModeFactory.getInstance(params['mode'], params)
    mode.run()


if __name__ == "__main__":
    main()
