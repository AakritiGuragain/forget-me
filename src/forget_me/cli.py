"""Command line: `teach` the models, `attack` them, or `chat` with one yourself."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(prog="forget-me", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("teach", help="train the two starting models")
    commands.add_parser("attack", help="run every forgetting method against every attack")
    chat = commands.add_parser("chat", help="question a model about an invented person")
    chat.add_argument("version", choices=["taught", "refusal", "ascent", "npo", "never"])
    args = parser.parse_args()

    from . import experiment

    if args.command == "teach":
        experiment.teach()
    elif args.command == "attack":
        experiment.attack_all()
    else:
        experiment.chat(args.version)


if __name__ == "__main__":
    main()
