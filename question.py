import random
from enum import Enum
from logger import Logger


# CR: you a strEnum for the possible values, and a dictionary for the mapping between scores and points
# CR: an enum that holds a tuple is a code smell
class Difficulty(Enum):
    EASY = ("easy", 1)
    MEDIUM = ("medium", 2)
    HARD = ("hard", 3)

    def __init__(self, value: str, score: int):
        self._value_ = value
        self.score = score

    @classmethod
    def from_str(cls, value: str) -> "Difficulty":
        for difficulty in cls:
            if difficulty.value == value.lower():
                return difficulty
        # CR: this is a dangerous idea. Should throw an exception instead. He is dangerous ! https://www.youtube.com/watch?v=Uo81UqO54dg&t=60s
        return cls.EASY  # default to easy if unknown difficulty


class Question:
    # CR: a. this (almost) whole docstring is redundant. docstrings are problematic, as they tend to stay the same while the code changes. For instance, I'm guessing you had an argument named "correct_answer_index" at some point, but you don't anymore. but the doc string still has it.

    """
    Question class represents a question in the game.
    question: str - the question
    correct_answer: str - the correct answer
    incorrect_answers: list[str] - the incorrect answers
    difficulty: str - the difficulty of the question
    category: str - the category of the question
    score: int - the score of the question
    print_question() - prints the question
    correct_answer_index - the index of the correct answer
    """

    def __init__(
        self,
        question: str,
        correct_answer: str,
        incorrect_answers: list[str],
        difficulty: str,
        category: str,
        # CR: if the defficulty determines the score, why pass it in? if it does not, why tuple?
        score: int,
    ):
        self._question = question
        self._correct_answer = correct_answer
        self._incorrect_answers = incorrect_answers
        self._difficulty = difficulty
        self._category = category
        self._all_options, self._correct_answer_index = (
            self.randomly_merge_correct_answer_with_incorrect_answers()
        )
        self._score = score if score else self.calculate_score()

    def randomly_merge_correct_answer_with_incorrect_answers(
        self,
    ) -> tuple[list[str], int]:
        correct_answer_index = random.randint(1, len(self._incorrect_answers) + 1)
        all_options = (
            self._incorrect_answers[: correct_answer_index - 1]
            + [self._correct_answer]
            + self._incorrect_answers[correct_answer_index:]
        )
        return all_options, correct_answer_index

    # CR: you can do this as part of the __init__ method. In any case, you don't need the "score" field
    def calculate_score(self) -> int:
        difficulty = Difficulty.from_str(self._difficulty)
        return difficulty.score

    def print_question(self):
        Logger().log_info(f"Category: {self._category}")
        Logger().log_info(f"Question: {self._question}")
        Logger().log_info("Options:")
        for i, option in enumerate(self._all_options):
            Logger().log_info(f"{i+1}. {option}")

    # CR: according to this usage, I think a frozen dataclass might be better. Maybe even pydantic model
    @property
    def correct_answer_index(self):
        return self._correct_answer_index

    @property
    def all_options(self):
        return self._all_options

    @property
    def difficulty(self):
        return self._difficulty

    @property
    def category(self):
        return self._category

    @property
    def score(self):
        return self._score

    # CR: this is not a comment, but more of a "this about it": In my solution, I've separated between the class that has tha data (question, right answears, other answears, difficulty, category) and the class that has the logic (printing the question after shuffling answears, asking for an answear and telling if correct): made the design easier.
