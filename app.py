from flask import Flask, render_template, request, redirect, url_for, session
import random
import json
import os
from datetime import datetime


app = Flask(__name__)

app.secret_key = "hangman-secret-key-change-this-if-you-want"

SCORE_FILE = "scores.json"


# ============================================================
# GAME SETTINGS
# ============================================================

QUESTIONS_PER_LEVEL = 3
TOTAL_LEVELS = 3
LIVES_PER_QUESTION = 6


TIME_LIMITS = {
    "EASY": 60,
    "MEDIUM": 50,
    "HARD": 40
}


# ============================================================
# LEVELS
# ============================================================

LEVELS = {

    1: {
        "name": "EASY",
        "emoji": "🌱",
        "base_score": 150,
        "description": "Warm up your brain!"
    },

    2: {
        "name": "MEDIUM",
        "emoji": "⚡",
        "base_score": 250,
        "description": "Things are getting interesting..."
    },

    3: {
        "name": "HARD",
        "emoji": "🔥",
        "base_score": 400,
        "description": "Only sharp minds survive!"
    }

}


# ============================================================
# HANGMAN DRAWINGS
# ============================================================

HANGMAN = [

r"""
  -------
  |    |
       |
       |
       |
       |
""",

r"""
  -------
  |    |
  O    |
       |
       |
       |
""",

r"""
  -------
  |    |
  O    |
  |    |
       |
       |
""",

r"""
  -------
  |    |
  O    |
 /|    |
       |
       |
""",

r"""
  -------
  |    |
  O    |
 /|\   |
       |
       |
""",

r"""
  -------
  |    |
  O    |
 /|\   |
 /     |
       |
""",

r"""
  -------
  |    |
  O    |
 /|\   |
 / \   |
       |
"""
]


# ============================================================
# QUESTION BANK
# ============================================================

QUESTIONS = [

    {
        "word": "banana",
        "hint": "I am a yellow fruit that grows in bunches.",
        "definition": "A long, curved yellow fruit that grows in clusters."
    },

    {
        "word": "coffee",
        "hint": "I am a hot drink made from roasted beans.",
        "definition": "A drink prepared from roasted and ground coffee beans."
    },

    {
        "word": "rabbit",
        "hint": "I have long ears and love to hop.",
        "definition": "A small mammal known for its long ears and hopping."
    },

    {
        "word": "letter",
        "hint": "I can be written, typed, or sent, and I contain words.",
        "definition": "A written or printed message sent from one person to another."
    },

    {
        "word": "school",
        "hint": "I am a place where students go to learn.",
        "definition": "An institution where people receive education."
    },

    {
        "word": "success",
        "hint": "I happen when you achieve what you wanted.",
        "definition": "The achievement of a desired goal or result."
    },

    {
        "word": "balloon",
        "hint": "I am a floating object often filled with air or gas.",
        "definition": "A flexible object that can float when filled with gas."
    },

    {
        "word": "committee",
        "hint": "I am a group of people chosen for a particular task.",
        "definition": "A group appointed to perform a particular function."
    },

    {
        "word": "chocolate",
        "hint": "I am a sweet treat that can be dark, milk, or white.",
        "definition": "A food made mainly from cocoa, often sweetened."
    },

    {
        "word": "adventure",
        "hint": "I am an exciting journey or experience.",
        "definition": "An unusual, exciting, or daring experience."
    },

    {
        "word": "treasure",
        "hint": "I am something valuable that pirates love to search for.",
        "definition": "A collection of valuable or precious things."
    },

    {
        "word": "volcano",
        "hint": "I am a mountain that can erupt with lava.",
        "definition": "An opening in Earth's crust through which lava and gases can escape."
    },

    {
        "word": "penguin",
        "hint": "I am a bird that cannot fly but am an excellent swimmer.",
        "definition": "A flightless seabird adapted for swimming."
    },

    {
        "word": "rainbow",
        "hint": "I appear in the sky with many colors after rain.",
        "definition": "An arc of colors produced when light interacts with water droplets."
    },

    {
        "word": "puzzle",
        "hint": "I make you think hard, and solving me can be satisfying.",
        "definition": "A problem or game designed to test reasoning or ingenuity."
    },

    {
        "word": "wizard",
        "hint": "I am a magical person who can cast spells.",
        "definition": "A fictional person who practices magic."
    },

    {
        "word": "dragon",
        "hint": "I am a mythical creature often described as breathing fire.",
        "definition": "A legendary creature commonly portrayed as a giant reptile."
    },

    {
        "word": "pirate",
        "hint": "I sail the seas looking for treasure.",
        "definition": "A person who attacks and robs ships at sea."
    },

    {
        "word": "rocket",
        "hint": "I can fly into space and carry astronauts.",
        "definition": "A vehicle powered by rocket engines, often used for space travel."
    },

    {
        "word": "butterfly",
        "hint": "I start as a caterpillar and eventually grow beautiful wings.",
        "definition": "A winged insect that develops from a caterpillar."
    },

    {
        "word": "watermelon",
        "hint": "I am a large juicy fruit with green skin and red flesh.",
        "definition": "A large fruit with a thick green rind and juicy interior."
    },

    {
        "word": "bookkeeper",
        "hint": "I keep financial records and manage accounts.",
        "definition": "A person responsible for maintaining financial records."
    },

    {
        "word": "mississippi",
        "hint": "I am a U.S. state famous for my repeated letters.",
        "definition": "A U.S. state in the southeastern United States."
    },

    {
        "word": "dinosaur",
        "hint": "I am a giant reptile-like animal that lived millions of years ago.",
        "definition": "A member of a large group of extinct reptiles that lived long ago."
    },

    {
        "word": "spaceship",
        "hint": "I am a vehicle designed to travel through outer space.",
        "definition": "A spacecraft designed to travel beyond Earth's atmosphere."
    },

    {
        "word": "hamburger",
        "hint": "I am a popular fast-food meal made with a bun and a patty.",
        "definition": "A sandwich containing a cooked patty inside a bun."
    },

    {
        "word": "umbrella",
        "hint": "I protect you from rain when you carry me over your head.",
        "definition": "A portable device used mainly to protect against rain."
    },

    {
        "word": "popcorn",
        "hint": "I am a snack that pops when heated.",
        "definition": "A snack made from kernels of corn that expand when heated."
    },

    {
        "word": "monster",
        "hint": "I am a scary creature often found in stories.",
        "definition": "An imaginary creature usually portrayed as frightening."
    }

]


# ============================================================
# VOCABULARY REWARDS
# ============================================================

VOCAB_REWARDS = [

    {
        "word": "serendipity",
        "definition": "A fortunate discovery made unexpectedly."
    },

    {
        "word": "ephemeral",
        "definition": "Something that lasts for a very short time."
    },

    {
        "word": "eloquent",
        "definition": "Fluent or persuasive in speaking or writing."
    },

    {
        "word": "resilient",
        "definition": "Able to recover quickly from difficulties."
    },

    {
        "word": "meticulous",
        "definition": "Extremely careful and precise."
    },

    {
        "word": "ambiguous",
        "definition": "Having more than one possible meaning."
    }

]


# ============================================================
# SCORE FILE
# ============================================================

def load_scores():

    if not os.path.exists(SCORE_FILE):
        return []

    try:

        with open(SCORE_FILE, "r", encoding="utf-8") as file:

            data = json.load(file)

            if isinstance(data, list):
                return data

            return []

    except (json.JSONDecodeError, OSError):

        return []


def save_score():

    scores = load_scores()

    entry = {

        "name": session.get(
            "name",
            "Player"
        ),

        "score": int(
            session.get(
                "score",
                0
            )
        ),

        "levels_won": int(
            session.get(
                "levels_won",
                0
            )
        ),

        "questions_won": int(
            session.get(
                "questions_won",
                0
            )
        ),

        "date": datetime.now().strftime(
            "%d %b"
        ),

        "time": datetime.now().strftime(
            "%I:%M %p"
        )

    }

    # IMPORTANT:
    # Every completed game gets a NEW entry.
    scores.append(entry)

    scores.sort(
        key=lambda player: int(
            player.get(
                "score",
                0
            )
        ),
        reverse=True
    )

    # Keep the best five games.
    scores = scores[:5]

    with open(
        SCORE_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            scores,
            file,
            indent=4,
            ensure_ascii=False
        )


def add_medals(scores):

    medals = [
        "🥇 Gold",
        "🥈 Silver",
        "🥉 Bronze",
        "⭐ Star",
        "⭐ Star"
    ]

    for index, player in enumerate(scores):

        if index < len(medals):

            player["medal"] = medals[index]

        else:

            player["medal"] = "⭐ Star"

    return scores


# ============================================================
# GAME HELPERS
# ============================================================

def current_level():

    return int(
        session.get(
            "level",
            1
        )
    )


def current_level_info():

    return LEVELS[
        current_level()
    ]


def current_level_name():

    return current_level_info()["name"]


def current_time_limit():

    return TIME_LIMITS[
        current_level_name()
    ]


# ============================================================
# TIMER
# ============================================================

def start_timer():

    session["question_started"] = (
        datetime.now().timestamp()
    )


def elapsed_time():

    started = session.get(
        "question_started"
    )

    if started is None:
        return 0

    elapsed = (
        datetime.now().timestamp()
        - started
    )

    return max(
        0,
        int(elapsed)
    )


def remaining_time():

    return max(
        0,
        current_time_limit()
        - elapsed_time()
    )


# ============================================================
# CHOOSE QUESTION
# ============================================================

def choose_question():

    used_questions = session.get(
        "used_questions",
        []
    )

    available = [

        index

        for index in range(
            len(QUESTIONS)
        )

        if index not in used_questions

    ]

    if not available:

        used_questions = []

        available = list(
            range(
                len(QUESTIONS)
            )
        )

    index = random.choice(
        available
    )

    used_questions.append(
        index
    )

    session["used_questions"] = (
        used_questions
    )

    question = QUESTIONS[index]

    session["word"] = question["word"]

    session["hint"] = question["hint"]

    session["definition"] = (
        question["definition"]
    )

    session["current"] = (
        "_" * len(
            question["word"]
        )
    )

    session["used_letters"] = []

    session["lives"] = LIVES_PER_QUESTION

    start_timer()


# ============================================================
# INITIALIZE GAME
# ============================================================

def initialize_game(name):

    session.clear()

    session["name"] = name

    session["score"] = 0

    session["questions_won"] = 0

    session["levels_won"] = 0

    session["level"] = 1

    session["question_no"] = 1

    session["used_questions"] = []

    session["game_saved"] = False

    session["game_over"] = False

    choose_question()


# ============================================================
# HOME
# ============================================================

@app.route(
    "/",
    methods=["GET", "POST"]
)
def home():

    if request.method == "POST":

        action = request.form.get(
            "action"
        )

        if action == "start":

            name = request.form.get(
                "name",
                "Player"
            ).strip()

            if not name:

                name = "Player"

            initialize_game(name)

            return redirect(
                url_for("game")
            )

    return render_template(
        "game.html",
        start=True
    )


# ============================================================
# GAME
# ============================================================

@app.route(
    "/game",
    methods=["GET", "POST"]
)
def game():

    if "name" not in session:

        return redirect(
            url_for("home")
        )


    # ========================================================
    # POST ACTION
    # ========================================================

    if request.method == "POST":

        action = request.form.get(
            "action"
        )


        # ====================================================
        # QUIT
        # ====================================================

        if action == "quit":

            save_game_once()

            return redirect(
                url_for("leaderboard")
            )


        # ====================================================
        # NEXT QUESTION
        # ====================================================

        if action == "next_question":

            if session.get(
                "game_over",
                False
            ):

                return redirect(
                    url_for("home")
                )

            session["question_no"] += 1

            choose_question()

            return redirect(
                url_for("game")
            )


        # ====================================================
        # NEXT LEVEL
        # ====================================================

        if action == "next_level":

            if current_level() >= TOTAL_LEVELS:

                return redirect(
                    url_for("leaderboard")
                )

            session["level"] += 1

            session["question_no"] = 1

            choose_question()

            return redirect(
                url_for("game")
            )


        # ====================================================
        # FINISH
        # ====================================================

        if action == "finish":

            save_game_once()

            return redirect(
                url_for("leaderboard")
            )


        # ====================================================
        # GUESS
        # ====================================================

        if action == "guess":

            return process_guess()


    return render_game()


# ============================================================
# PROCESS GUESS
# ============================================================

def process_guess():

    guess = request.form.get(
        "guess",
        ""
    ).lower().strip()

    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    if not guess.isalpha():

        return render_game(
            error="⚠️ Letters only, please!"
        )


    word = session["word"]

    # --------------------------------------------------------
    # SERVER-SIDE TIMER
    # --------------------------------------------------------

    elapsed = elapsed_time()

    if elapsed >= current_time_limit():

        session["lives"] = 0

        session["game_over"] = True

        save_game_once()

        return render_game(
            result="lose",
            loss_message="⏰ TIME'S UP!"
        )


    # ========================================================
    # COMPLETE WORD GUESS
    # ========================================================

    if len(guess) == len(word):

        if guess == word:

            return handle_win(
                elapsed
            )

        session["lives"] = 0

        session["game_over"] = True

        save_game_once()

        return render_game(
            result="lose",
            loss_message="💥 WRONG WORD!"
        )


    # ========================================================
    # SINGLE LETTER
    # ========================================================

    if len(guess) != 1:

        return render_game(
            error=(
                "Enter one letter "
                "or the complete word."
            )
        )


    used_letters = session.get(
        "used_letters",
        []
    )


    # ========================================================
    # REPEATED LETTER
    # ========================================================

    if guess in used_letters:

        return render_game(
            error=(
                "🔁 You already guessed "
                "that letter!"
            )
        )


    used_letters.append(
        guess
    )

    session["used_letters"] = (
        used_letters
    )


    # ========================================================
    # CORRECT LETTER
    # ========================================================

    if guess in word:

        current = list(
            session["current"]
        )

        for index, letter in enumerate(word):

            if letter == guess:

                current[index] = guess

        session["current"] = "".join(
            current
        )


    # ========================================================
    # WRONG LETTER
    # ========================================================

    else:

        session["lives"] -= 1


    # ========================================================
    # WORD CRACKED
    # ========================================================

    if session["current"] == word:

        elapsed = elapsed_time()

        return handle_win(
            elapsed
        )


    # ========================================================
    # OUT OF LIVES
    # ========================================================

    if session["lives"] <= 0:

        session["game_over"] = True

        save_game_once()

        return render_game(
            result="lose",
            loss_message="💀 OUT OF LIVES!"
        )


    # ========================================================
    # CONTINUE
    # ========================================================

    return render_game()


# ============================================================
# HANDLE WIN
# ============================================================

def handle_win(elapsed):

    level = current_level()

    level_info = current_level_info()

    base_score = level_info[
        "base_score"
    ]

    time_limit = TIME_LIMITS[
        level_info["name"]
    ]


    # --------------------------------------------------------
    # TIME BONUS
    # --------------------------------------------------------

    remaining = max(
        0,
        time_limit - elapsed
    )

    time_bonus = remaining * 2


    # --------------------------------------------------------
    # LIVES BONUS
    # --------------------------------------------------------

    lives = session.get(
        "lives",
        LIVES_PER_QUESTION
    )

    lives_bonus = lives * 5


    # --------------------------------------------------------
    # ROUND SCORE
    # --------------------------------------------------------

    round_score = (
        base_score
        + time_bonus
        + lives_bonus
    )


    session["score"] += round_score

    session["questions_won"] += 1


    # ========================================================
    # LEVEL COMPLETE?
    # ========================================================

    level_complete = (

        session["question_no"]
        == QUESTIONS_PER_LEVEL

    )


    if level_complete:

        session["levels_won"] += 1

        reward_index = (

            session["levels_won"] - 1

        ) % len(
            VOCAB_REWARDS
        )

        reward = VOCAB_REWARDS[
            reward_index
        ]


        # ====================================================
        # FINAL LEVEL
        # ====================================================

        if level == TOTAL_LEVELS:

            save_game_once()

            return render_game(

                result="game_complete",

                round_score=round_score,

                base_score=base_score,

                time_bonus=time_bonus,

                lives_bonus=lives_bonus,

                elapsed=elapsed,

                reward_word=reward["word"],

                reward_definition=(
                    reward["definition"]
                )

            )


        # ====================================================
        # NORMAL LEVEL COMPLETE
        # ====================================================

        return render_game(

            result="level_complete",

            round_score=round_score,

            base_score=base_score,

            time_bonus=time_bonus,

            lives_bonus=lives_bonus,

            elapsed=elapsed,

            reward_word=reward["word"],

            reward_definition=(
                reward["definition"]
            )

        )


    # ========================================================
    # NORMAL WORD CRACKED
    # ========================================================

    return render_game(

        result="word_win",

        round_score=round_score,

        base_score=base_score,

        time_bonus=time_bonus,

        lives_bonus=lives_bonus,

        elapsed=elapsed

    )


# ============================================================
# SAVE GAME ONLY ONCE
# ============================================================

def save_game_once():

    if session.get(
        "game_saved",
        False
    ):

        return

    save_score()

    session["game_saved"] = True


# ============================================================
# RENDER GAME
# ============================================================

def render_game(
    result=None,
    error=None,
    loss_message=None,
    round_score=0,
    base_score=0,
    time_bonus=0,
    lives_bonus=0,
    elapsed=0,
    reward_word=None,
    reward_definition=None
):

    level = current_level()

    level_info = current_level_info()

    time_limit = TIME_LIMITS[
        level_info["name"]
    ]


    actual_elapsed = (
        elapsed_time()
    )


    remaining = max(
        0,
        time_limit - actual_elapsed
    )


    # --------------------------------------------------------
    # Hangman safety
    # --------------------------------------------------------

    lives = session.get(
        "lives",
        LIVES_PER_QUESTION
    )

    lives = max(
        0,
        min(
            LIVES_PER_QUESTION,
            lives
        )
    )


    hangman_index = (
        LIVES_PER_QUESTION - lives
    )


    return render_template(

        "game.html",


        # ====================================================
        # SCREEN STATE
        # ====================================================

        start=False,

        result=result,

        error=error,

        loss_message=loss_message,


        # ====================================================
        # PLAYER
        # ====================================================

        name=session.get(
            "name",
            "Player"
        ),

        score=session.get(
            "score",
            0
        ),

        questions_won=session.get(
            "questions_won",
            0
        ),

        levels_won=session.get(
            "levels_won",
            0
        ),


        # ====================================================
        # LEVEL
        # ====================================================

        level=level,

        level_name=level_info[
            "name"
        ],

        level_emoji=level_info[
            "emoji"
        ],

        level_description=level_info[
            "description"
        ],


        # ====================================================
        # QUESTION PROGRESS
        # ====================================================

        question_no=session.get(
            "question_no",
            1
        ),

        questions_per_level=(
            QUESTIONS_PER_LEVEL
        ),

        total_levels=TOTAL_LEVELS,


        # ====================================================
        # WORD
        # ====================================================

        word=session.get(
            "word",
            ""
        ),

        hint=session.get(
            "hint",
            ""
        ),

        definition=session.get(
            "definition",
            ""
        ),

        current=session.get(
            "current",
            ""
        ),

        used=session.get(
            "used_letters",
            []
        ),


        # ====================================================
        # LIVES
        # ====================================================

        lives=lives,

        max_lives=LIVES_PER_QUESTION,


        # ====================================================
        # HANGMAN
        # ====================================================

        hangman=HANGMAN[
            hangman_index
        ],


        # ====================================================
        # TIMER
        # ====================================================

        time_limit=time_limit,

        elapsed=actual_elapsed,

        remaining_time=remaining,


        # ====================================================
        # SCORE BREAKDOWN
        # ====================================================

        round_score=round_score,

        base_score=base_score,

        time_bonus=time_bonus,

        lives_bonus=lives_bonus,


        # ====================================================
        # VOCABULARY
        # ====================================================

        reward_word=reward_word,

        reward_definition=reward_definition

    )


# ============================================================
# LEADERBOARD
# ============================================================

@app.route("/leaderboard")
def leaderboard():

    scores = load_scores()

    scores = add_medals(
        scores
    )

    return render_template(

        "game.html",

        leaderboard=True,

        scores=scores,

        final_score=session.get(
            "score",
            0
        ),

        name=session.get(
            "name",
            "Player"
        )

    )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )
