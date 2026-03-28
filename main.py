#!/usr/bin/env python3
"""
NBA Player Prop Projection System - Main Entry Point

CLI application that produces daily NBA player prop projections.
"""

import argparse
import sys
from config import ODDS_API_KEY, DATABASE_PATH


def main():
    parser = argparse.ArgumentParser(description="NBA Player Prop Projections")
    parser.add_argument(
        "--date", default="today", help="Date for projections (YYYY-MM-DD or 'today')"
    )
    args = parser.parse_args()

    # TODO: Implement core logic
    print("NBA Player Prop Projection System")
    print(f"Fetching projections for {args.date}")
    print("API Key configured:", bool(ODDS_API_KEY))
    print("Database path:", DATABASE_PATH)
    print(
        "\n⚠️  This is a skeleton implementation. Agents should implement the full functionality."
    )


if __name__ == "__main__":
    main()
