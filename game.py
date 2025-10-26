import random
from question import Question
from player import Player
from logger import Logger


class Game:
    # CR: a. docstring is redundant
    """
    Game class represents the game itself.
    questions: list[Question] - the list of questions
    players: list[Player] - the list of players
    use_category_extension: bool - whether the category extension is used
    use_score_variation_extension: bool - whether the score variation extension is used
    start() - starts the game
    fetch_random_question() -> Question - fetches a random question from the list of questions
    """

    def __init__(
        self,
        questions: list,
        players: list[Player],
        use_category_extension: bool,
        use_score_variation_extension: bool,
    ):
        self.questions = questions
        self.players = players
        self.use_category_extension = use_category_extension
        self.score_override = None if use_score_variation_extension else 1

    # CR: you have a mypy error imn this line. You need to specify that mask is Optional ( list[int] | None)
    def fetch_random_question(self, mask: list[int] = None) -> Question:
        # CR: what is mask? better name needed (not docstring. better name)
        if mask is not None and len(mask) > 0:
            question_index = random.choice(mask)
        else:
            question_index = random.randint(0, len(self.questions) - 1)
        # CR: should probably let the typing system know this is a dict
        question_data = self.questions[question_index]
        score = (
            self.score_override if self.score_override else question_data.get("score")
        )
        question = Question(
            # CR: why all the ".get"? this will not throw if one of them is missing (as "get" returns None if the key is missing). Is that what you want?
            question_data.get("question"),
            question_data.get("correct_answer"),
            question_data.get("incorrect_answers"),
            question_data.get("difficulty"),
            question_data.get("category"),
            score,
        )
        self.questions.pop(question_index)
        return question

    # TODO: This is not scalable, for large number of questions, this will be too slow.
    # for this purpose it is better to do it once at the start of the game and keep it as pairs of category-count.
    # this will allow us to dynamically handle categories avilabilty as game progresses.
    # CR: I agree, I think you should have done that: keep the questions organized as mapping from categories to list of questions
    def fetch_available_categories(self) -> list[str]:
        available_categories = [q.get("category") for q in self.questions]
        return list(set(available_categories))

    def pretty_print_categories_with_numbers(self, categories: list[str]):
        # CR: "cat_string" is not a good name. Meow
        cat_string = ""
        # CR: you can use enumerate starting from 1: "for i, category in enumerate(categories, start=1):" instead of adding 1
        for i, category in enumerate(categories):
            cat_string += f"{i+1}. {category}\n"
        return cat_string
        # CR: another options here was this: return "\n".join([f"{i}. {cat}" for i, cat in enumerate(categories, start=1)])

    # CR: this is not intuitive logic - having determine winner return -1, 0 or 1. Why not return the player that one, or "tie" or something else
    def determine_winner(self):
        if self.players[0].score == self.players[1].score:
            return -1
        else:
            return 0 if self.players[0].score > self.players[1].score else 1

    def get_category_from_user(self, available_categories: list[str]) -> int:
        pretty_print_categories_with_numbers = (
            self.pretty_print_categories_with_numbers(available_categories)
        )
        Logger().log_info(
            f"Available categories:\n{pretty_print_categories_with_numbers}"
        )
        while True:
            category = input("Enter the category number you want to play in: ")
            # CR: should have invert the condition and allow to break, and continue in any other case
            if not category.isdigit() or int(category) - 1 not in range(
                len(available_categories)
            ):
                Logger().log_failure("Invalid category number, please try again")
                continue
            break
        return int(category)

    def create_categories_mask(self) -> list[int]:
        # CR: first this, check if use_category_extension is True, if not, immediatly return None.
        category_mask = None
        available_categories = self.fetch_available_categories()
        if self.use_category_extension:
            category = self.get_category_from_user(available_categories)
            category_mask = []
            # CR: I would suggest first getting the categories, and then numbering them separately (as it's part of the interaction with the user)
            for idx, q in enumerate(self.questions):
                if q.get("category") == available_categories[category - 1]:
                    category_mask.append(idx)
        return category_mask

    def print_intro(self):
        Logger().log_info("-----------------------------------------")
        Logger().log_info("Welcome to the Trivia Game!")
        Logger().log_info(
            "You will be asked a series of questions, and you will need to answer them correctly to win."
        )
        Logger().log_info(
            "Each question will have a category, and you will have the option to remain on the same category (if available) or change to a switch randomly to a different category."
        )
        if self.players[0].using_lifelines:
            Logger().log_info(
                "You will have lifelines - you can skip the question. The question will be thrown away and your turn would end without earning any points."
            )
        Logger().log_success("Good luck!")

    def print_outro(self):
        Logger().log_failure("-----------------------------------------")
        Logger().log_failure("GAME OVER!")
        Logger().log_failure("-----------------------------------------")
        Logger().log_warning(
            f"{self.players[0].name} has {self.players[0].score} points."
        )
        Logger().log_warning(
            f"{self.players[1].name} has {self.players[1].score} points."
        )
        winner_index = self.determine_winner()
        if winner_index == -1:
            Logger().log_warning("It's a tie!")
        else:
            Logger().log_success(
                f"Winner: {self.players[winner_index].name} with {self.players[winner_index].score} points."
            )
        Logger().log_info("-----------------------------------------")

    def play(self):
        self.print_intro()

        round_number = 0
        while len(self.questions) > 0:
            # CR: why?
            if not round_number % 2:
                Logger().log_success(
                    f"------------------Round {int(round_number//2)+1}--------------------------------"
                )
            Logger().log_info(
                f"current Scores: {self.players[0].name}: {self.players[0].score} (playing) | {self.players[1].name}: {self.players[1].score} (waiting)"
            )

            player = self.players[0]
            player.print_status()

            category_mask = self.create_categories_mask()
            question = self.fetch_random_question(category_mask)
            question.print_question()

            answer = self.players[0].answer_question(question)
            if answer is not None:
                if int(answer) == question.correct_answer_index:
                    self.players[0].update_score(question.score)
                else:
                    Logger().log_failure("Wrong answer!")
                    Logger().log_warning(f"{self.players[1].name} has now a chance!")
                    self.players[1].print_status()
                    answer = self.players[1].answer_question(question)
                    if answer is not None:
                        if int(answer) == question.correct_answer_index:
                            self.players[1].update_score(question.score)
            self.players = self.players[::-1]
            round_number += 1

        self.print_outro()
