import random
from enum import Enum
from logger import Logger


class Difficulty(Enum):
    EASY = ("easy", 1)
    MEDIUM = ("medium", 2)
    HARD = ("hard", 3)

    def __init__(self, value: str, score: int):
        self._value_ = value
        self.score = score

    @classmethod
    def from_str(cls, value: str) -> 'Difficulty':
        for difficulty in cls:
            if difficulty.value == value.lower():
                return difficulty
        return cls.EASY  # default to easy if unknown difficulty

class Question:
    '''
    Question class represents a question in the game.
    question: str - the question
    correct_answer: str - the correct answer
    incorrect_answers: list[str] - the incorrect answers
    difficulty: str - the difficulty of the question
    category: str - the category of the question
    score: int - the score of the question
    print_question() - prints the question
    correct_answer_index - the index of the correct answer
    '''
    def __init__(self, question: str, correct_answer: str, incorrect_answers: list[str], difficulty: str, category: str, score: int):
        self._question = question
        self._correct_answer = correct_answer
        self._incorrect_answers = incorrect_answers
        self._difficulty = difficulty
        self._category = category
        self._all_options, self._correct_answer_index = self.randomly_merge_correct_answer_with_incorrect_answers()
        self._score = score if score else self.calculate_score()
    
    def randomly_merge_correct_answer_with_incorrect_answers(self) -> tuple[list[str], int]:
        correct_answer_index = random.randint(1, len(self._incorrect_answers)+1)
        all_options = self._incorrect_answers[:correct_answer_index-1] + [self._correct_answer] + self._incorrect_answers[correct_answer_index:]
        return all_options, correct_answer_index

    def calculate_score(self) -> int:
        difficulty = Difficulty.from_str(self._difficulty)
        return difficulty.score

    def print_question(self):  
        Logger().log_info(f"Category: {self._category}")
        Logger().log_info(f"Question: {self._question}")
        Logger().log_info("Options:")
        for i, option in enumerate(self._all_options):
            Logger().log_info(f"{i+1}. {option}")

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
