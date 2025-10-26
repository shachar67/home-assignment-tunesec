"""
# CR: again, most of this docstring is redundant. I can surmise that a player represents a player, and "name" is his name. Also, even if you find that docstrings are needed (which is rare) put the docstrings as near as possible to what they describe (the class)
Player class represents a player in the game.
name: str - the name of the player
score: int - the score of the player
lifelines: int - the number of lifelines the player has
using_lifelines: bool - whether the player is using a lifeline
update_score(points: int) - updates the score of the player
answer_question(question: Question) -> int - answers the question and returns the answer
print_status() - prints the status of the player
"""

from dataclasses import dataclass
from question import Question
from logger import Logger


@dataclass
class Player:
    name: str
    score: int = 0
    # CR: you don't need both "using_lifelines" and "lifelines". You can just have "lifelines", and if it is >0, the player is using lifelines
    using_lifelines: bool = False
    lifelines: int = (
        0  # only used if using_lifelines is True, otherwise it is set to 0 by default. # CR: this kinds of comments is usually written ABOVE the field it describes
    )

    def __post_init__(self):
        # CR: should probably be calculated before the instantiation of the object, and passed in
        self.lifelines = 2 if self.using_lifelines else 0

    def update_score(self, points: int):
        self.score += points

    def _get_answer_prompt(self) -> str:
        base_prompt = f"{self.name}, what is your answer?\nremember to use a number to choose the correct answer"
        if self.using_lifelines:
            return f"{base_prompt} or type 'lifeline' to use a lifeline \n"
        return f"{base_prompt}\n"

    def answer_question(self, question: Question) -> int:
        answer = input(self._get_answer_prompt()).strip().lower()

        if self.using_lifelines and answer == "lifeline":
            if self.lifelines > 0:
                self.lifelines -= 1
                return None
            Logger().log_failure("You have no lifelines left")
            return self.answer_question(question)

        # CR: while this is logically correct, it is better to use "try except" for this kind of thing, it is clearer to the reader what've meant to do
        if answer.isdigit():
            return int(answer)

        Logger().log_failure("Invalid answer, please try again")
        # CR: recursion is not a good idea here. recursion is best used of a recursive data structure (like a tree). here a loop would do.
        # CR: clarification:
        return self.answer_question(question)

    def print_status(self):
        if self.using_lifelines:
            Logger().log_magenta(
                f"Player {self.name}'s turn. {self.lifelines} lifeline(s) left."
            )
        else:
            Logger().log_magenta(f"Player {self.name}'s turn.")
