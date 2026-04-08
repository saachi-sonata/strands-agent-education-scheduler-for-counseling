#!/usr/bin/env python3
"""Local interactive CLI for the Education Scheduler for Counseling agent."""

from dotenv import load_dotenv

load_dotenv()

from agents.education_scheduler_for_counseling import create_education_scheduler_for_counseling_agent

def main():
    agent = create_education_scheduler_for_counseling_agent()
    print("Education Scheduler for Counseling agent ready. Type 'quit' to exit.\n")
    while True:
        prompt = input("You: ").strip()
        if prompt.lower() in ("quit", "exit"):
            break
        if not prompt:
            continue
        result = agent(prompt)
        print(f"\nAgent: {result}\n")

if __name__ == "__main__":
    main()
