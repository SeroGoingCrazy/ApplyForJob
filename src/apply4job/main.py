"""Entry point for the Apply4Job automated job hunting system."""

import argparse
import sys

from apply4job.utils.config_loader import load_env


def main():
    parser = argparse.ArgumentParser(description="Apply4Job - AI-powered automated job hunting")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Generate resumes without sending (default: True)")
    parser.add_argument("--no-dry-run", action="store_true", help="Actually send applications")
    parser.add_argument("--plot", action="store_true", help="Generate flow visualization and exit")
    args = parser.parse_args()

    # Load environment variables
    load_env()

    from apply4job.flow import JobHuntFlow

    flow = JobHuntFlow()

    if args.plot:
        flow.plot("apply4job_flow")
        print("Flow diagram saved to apply4job_flow.html")
        return

    if args.no_dry_run:
        print("[WARNING] Running in LIVE mode - applications will be sent!")
        response = input("Continue? (yes/no): ")
        if response.lower() != "yes":
            print("Aborted.")
            return

    flow.kickoff()


if __name__ == "__main__":
    main()
