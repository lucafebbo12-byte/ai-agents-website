#!/usr/bin/env python
import sys
import warnings
from pathlib import Path

from dotenv import load_dotenv

from crewai_website_gen.crew import CrewaiWebsiteGen

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

TOPIC = "RandomForest Model Guide with details and python code example with how to use"


def run():
    """
    Run the crew.
    """
    load_dotenv()

    # Avoid UnicodeEncodeError on Windows terminals that default to a legacy codepage.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    # Allow overriding the topic from the command line:
    #   crewai_website_gen "My topic"
    #   python -m crewai_website_gen.main "My topic"
    topic = " ".join(sys.argv[1:]).strip() if len(sys.argv) > 1 else TOPIC

    Path("output").mkdir(parents=True, exist_ok=True)
    inputs = {
        'topic': topic
    }
    CrewaiWebsiteGen().crew().kickoff(inputs=inputs)


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "topic": TOPIC
    }
    try:
        CrewaiWebsiteGen().crew().train(n_iterations=int(
            sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")


def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        CrewaiWebsiteGen().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")


def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "topic": TOPIC
    }
    try:
        CrewaiWebsiteGen().crew().test(n_iterations=int(
            sys.argv[1]), openai_model_name=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")
