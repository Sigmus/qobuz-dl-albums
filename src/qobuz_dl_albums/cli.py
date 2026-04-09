import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="qobuz-dl-albums")
    parser.add_argument("--output", default="albums.json")
    return parser
