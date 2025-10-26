import argparse
from game import Game
from player import Player
import json


def load_questions(questions_file: str) -> list[dict]:
    # CR: most of the docstring is redundant. Also, if your docstring is longer than the function, it is probably too long.
    """
    Load and validate questions from a JSON file.

    Args:
        questions_file (str): Path to the JSON file containing questions

    Returns:
        list[dict]: List of question dictionaries

    Raises:
        FileNotFoundError: If the questions file doesn't exist
        json.JSONDecodeError: If the file contains invalid JSON
        KeyError: If the JSON doesn't contain a 'questions' key
    """
    try:
        # CR: you can use pathlib.path to handle files and read from them with the "open" context manager
        with open(questions_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            # CR: you can use pydantic (https://docs.pydantic.dev/latest/) for structure validation
            if "questions" not in data:
                raise KeyError("Invalid question file format: missing 'questions' key")
            return data["questions"]
    except FileNotFoundError:
        raise FileNotFoundError(f"Questions file not found: {questions_file}")
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(
            f"Invalid JSON in questions file: {str(e)}", e.doc, e.pos
        )


def main():
    # CR: redundant docstring
    """
    Main entry point for the trivia game.

    Parses command line arguments, loads questions, and starts the game.
    The game requires an even number of questions to ensure fair play between two players.

    # CR: all of these should be explained in the "help" argument (as you did). NOT here
    Command line arguments:
        --questions_file: Path to JSON file containing questions (default: demo_questions.json)
        --player1: Name for player 1 (default: "player 1")
        --player2: Name for player 2 (default: "player 2")
        --ext1: Enable category choice extension
        --ext2: Enable score variation extension
        --ext3: Enable lifeline extension
    """
    # CR: it is better to build the parser in it's own function "build_parser" that returns the parser
    parser = argparse.ArgumentParser(
        description="A two-player trivia game with optional extensions."
    )
    parser.add_argument("--questions_file", type=str, default="demo_questions.json")
    parser.add_argument("--player1", type=str, default="player 1")
    parser.add_argument("--player2", type=str, default="player 2")
    parser.add_argument(
        "--ext1", action="store_true", help="activate category choice extension"
    )
    # CR: this is good usage of "store_true"
    parser.add_argument(
        "--ext2", action="store_true", help="activate score variation extension"
    )
    # CR: this is good usage of "store_true"
    parser.add_argument(
        "--ext3", action="store_true", help="activate lifeline extension"
    )
    args = parser.parse_args()
    questions = load_questions(args.questions_file)
    # CR: DO NOT count on assertions in production code, as they can be disabled with the -O flag. https://docs.python.org/3/using/cmdline.html#cmdoption-O
    # CR: instead write some "validate_arguments" function
    assert (
        len(questions) > 0
    ), "No questions found, please load a different questions file"
    assert (
        len(questions) % 2 == 0
    ), "Number of questions must be even, please load a different questions file"
    use_category_extension = args.ext1
    use_score_variation_extension = args.ext2
    use_lifelines = args.ext3

    # Validate player names
    # CR: do not use boolean checks on strings. Be explicit: "if args.player1.strip() == '' "
    if not args.player1.strip() or not args.player2.strip():
        raise ValueError("Player names cannot be empty")
    if args.player1.strip() == args.player2.strip():
        raise ValueError("Players must have different names")

    players = [
        Player(args.player1.strip(), using_lifelines=use_lifelines),
        Player(args.player2.strip(), using_lifelines=use_lifelines),
    ]
    game = Game(
        questions,
        players,
        use_category_extension=use_category_extension,
        use_score_variation_extension=use_score_variation_extension,
    )
    game.play()


if __name__ == "__main__":
    try:
        main()
    # CR: you can combine the 2 error handling
    except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError) as e:
        print(f"Error: {str(e)}")
        exit(1)
    except Exception as e:
        print(f"Unexpected error occurred: {str(e)}")
        exit(1)
