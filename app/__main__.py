"""Command line entry point of the dummy app."""
import argparse

from app.greet import greet
from app.version import VERSION


def main() -> None:
    """Print the version for --version, otherwise greet --to (--shout: caps)."""
    parser = argparse.ArgumentParser(prog="app")
    parser.add_argument("--to", default="World", help="who to greet")
    parser.add_argument("--shout", action="store_true", help="greet in capitals")
    parser.add_argument("--version", action="version", version=VERSION)
    parser_args = parser.parse_args()
    greeting = greet(parser_args.to)
    print(greeting.upper() if parser_args.shout else greeting)


if __name__ == "__main__":
    main()
