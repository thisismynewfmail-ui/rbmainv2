"""Page Turner: a pop-up runner with sixteen books.

You run through a giant pop-up book.  Every page tells its story two ways at
once, and a tap folds one telling flat and springs the other up.  The game is
static/js/pocket/worlds/page_turner.js (its opening comment is the guide to
making another book); what the site needs to know is here.
"""
from __future__ import annotations

WORLD = {
    "id": "page_turner",
    "name": "Page Turner",
    "genre": "Pop-up Runner",
    "added": "2026-12-27",
    "tagline": "Every page tells two stories. Tap to turn it over.",
    "description": (
        "Run through a giant pop-up book that is still unfolding as you get there. Every page tells its story two "
        "ways at once: raw and baked, day and bedtime, asleep and very much awake. One tap folds one telling flat and "
        "springs the other up, and whatever that tap would change is already drawn in front of you in ink. Leave it "
        "late and the wall slaps down at your toes. Catch the letters and whatever you spell comes true on the spot: "
        "BIG makes you a giant, and PIG, one letter out, gets you a pig. Behind you, riding a wave of spilled ink, come "
        "the two words nobody wants to reach: THE END."
    ),
    "colors": ["#e2412e", "#2e3a8c", "#ffd34e"],
    "features": ["16 books", "Swipe and tap", "80 words that come true", "Race your friends' ribbons",
                 "A Golden Nooger in every book", "One more go in half a second"],
    "howto": [
        {"title": "Swipe to dodge", "text": "Left and right change lanes, up jumps, down slides. Swipe anywhere, one "
                                            "after another, without lifting your thumb."},
        {"title": "Tap to turn the page", "text": "A tap folds everything standing flat and springs up the other "
                                                  "telling. A door drawn on something means a tap will open it. A "
                                                  "sketch means a tap will put something there."},
        {"title": "Leave it late", "text": "The later you save yourself, the more it pays. The last third of a second "
                                           "is a Cliffhanger."},
        {"title": "Spell something", "text": "Catch the gold letters and the word comes true for a few seconds. Once "
                                             "you know a word, look out for its wrong letter."},
        {"title": "Outrun THE END", "text": "Bumping into things only slows you down. When the wave of ink catches "
                                            "you, the story is over, and you can read what happened."},
    ],
    "guide": {
        "intensity": "gentle", "kind": "Endless runner",
        "note": "A quick, silly running game about reading ahead and turning the page. Runs last a minute or three, "
                "nobody is ever hurt (you go flat and become a picture), and the words are all from a list of eighty.",
    },
    "scripts": [
        "/static/js/pocket/worlds/page_turner.js",
        "/static/js/pocket/worlds/page_turner/deal.js",
        "/static/js/pocket/worlds/page_turner/stage.js",
        "/static/js/pocket/worlds/page_turner/words.js",
        "/static/js/pocket/worlds/page_turner/story.js",
        "/static/js/pocket/worlds/page_turner/maps_a.js",
        "/static/js/pocket/worlds/page_turner/maps_b.js",
        "/static/js/pocket/worlds/page_turner/maps_c.js",
    ],
    "score_rate": 3000,
    "score_burst": 20000,
    "maps": [
        {"id": "soup", "name": "Soup for Four Thousand",
         "blurb": "Grandma's cookbook, jam stains and all. Stand on the raw dough, tap to bake it, and the loaf throws "
                  "you clean over the cheese grater. Serves four thousand. Eventually.",
         "twist": "It rises: raw dough bakes under your feet and throws you",
         "difficulty": 1, "stars": [8500, 42000, 110000]},
        {"id": "wheres_tony", "name": "Where's Tony?",
         "blurb": "A lift-the-flap book with toothmarks in it. Three doors, one pair of shiny shoes. Is Tony behind "
                  "this one? No. That is a crocodile.",
         "twist": "Lift the flap: three doors shut the road, so read the clue and pick one",
         "difficulty": 1, "stars": [8500, 42000, 110000]},
        {"id": "crayons", "name": "Outside the Lines",
         "blurb": "A colouring book nobody has touched. Your feet are the crayon. Fill the picture in as you run, and "
                  "the cow at the disco gets up and dances.",
         "twist": "Colour it in: every step paints; fill the picture and it comes alive",
         "difficulty": 2, "stars": [7500, 38000, 105000]},
        {"id": "homework", "name": "The Dog Ate My Homework",
         "blurb": "This time it is true. Biscuit is eating the page you are running on. Get the sum right and he gets "
                  "a biscuit. Get it wrong and he gets the left lane.",
         "twist": "He only eats neat work: bites out of the road, bribed off with sums",
         "difficulty": 2, "stars": [7000, 38000, 100000]},
        {"id": "falling_piano", "name": "Sonata for Falling Piano",
         "blurb": "An orchestra, five lines, and a grand piano that left the top balcony some time ago. When the music "
                  "says play it again, play it again: faster, for double.",
         "twist": "Play it again: run eight rows of tune, then play them back, faster, for double",
         "difficulty": 2, "stars": [7000, 36000, 95000]},
        {"id": "princess_truck", "name": "The Princess and the Monster Truck",
         "blurb": "A mistake at the printer's: two books in one cover. Her tower is a stack of tyres, the royal coach "
                  "has two thousand horsepower, and you may ride on the roof.",
         "twist": "Hop on the roof: steer a ride that must be the right half of itself",
         "difficulty": 3, "stars": [5500, 34000, 90000]},
        {"id": "say_cheese", "name": "Everybody Say Cheese",
         "blurb": "Nana's photo album. In sepia everybody holds still. Tap, and the seaside of 1924 starts moving. Tap "
                  "again to stop the donkey somewhere more convenient.",
         "twist": "Hold it! Everything moves in colour and freezes in sepia",
         "difficulty": 3, "stars": [6000, 30000, 85000]},
        {"id": "insides", "name": "Your Amazing Insides",
         "blurb": "A guided tour of somebody who drank their fizzy pop too fast. Every eight beats: HIC! Everything "
                  "jumps, including you. That wall ahead was counting on it.",
         "twist": "HIC! Every eight beats the whole road throws you up",
         "difficulty": 3, "stars": [6000, 30000, 90000]},
        {"id": "big_lizards", "name": "Very Large Lizards",
         "blurb": "An encyclopedia you can climb. Up the tail, along the back, off the end of the nose. Do not turn her "
                  "to bones halfway along unless you can hop.",
         "twist": "The high road is alive: run along dinosaurs, or hop their bones",
         "difficulty": 3, "stars": [6500, 36000, 100000]},
        {"id": "daily_nooger", "name": "The Daily Nooger",
         "blurb": "A newspaper that comes true as you run under it. CHEESE ESCAPES. SHEEP ON ROAD. NOTHING HAPPENS. "
                  "Flip to the late edition if you do not like the news.",
         "twist": "Hot off the press: run under a headline and it happens for nine seconds",
         "difficulty": 3, "stars": [5000, 29000, 80000]},
        {"id": "kablooey", "name": "KABLOOEY! Issue One",
         "blurb": "Captain Nearly against The Inconvenience, who wants everybody to queue. Every panel has rules of its "
                  "own, and a gap before the next one.",
         "twist": "Every panel has its own rules: slow motion, low gravity, a queue",
         "difficulty": 4, "stars": [3500, 25000, 75000]},
        {"id": "haunted_index", "name": "The Haunted Index",
         "blurb": "At the back of the book the letters walk at night, always in the same order. A is for Axe. B is for "
                  "Bats. You know what comes next. Good.",
         "twist": "Always in alphabetical order: 26 obstacles, A to Z, so learn the alphabet",
         "difficulty": 4, "stars": [4500, 24000, 70000]},
        {"id": "shh", "name": "Shh! A Very Quiet Book",
         "blurb": "Everybody in this book is asleep. LOUD pays triple and wakes them up; a tap puts them back. How long "
                  "do you dare play the trombone?",
         "twist": "How loud do you dare? LOUD pays triple but wakes the book; SHH banks it",
         "difficulty": 4, "stars": [5000, 25000, 75000]},
        {"id": "two_ply", "name": "Two-Ply Tales",
         "blurb": "An adventure novel written on a toilet roll by somebody who really ran out of paper. Keep going left "
                  "and you come back round. Tap to run up the inside.",
         "twist": "Round and round: the road is a tube of six lanes, outside or inside",
         "difficulty": 4, "stars": [4500, 24000, 75000]},
        {"id": "untitled", "name": "Untitled (Draft Seven)",
         "blurb": "This one is still being written, and the author has not decided about you. The pencil draws trouble "
                  "wherever you are standing. So do not stand there.",
         "twist": "The pencil is watching: it draws in your lane, so never show it where you go",
         "difficulty": 5, "stars": [4000, 20000, 60000]},
        {"id": "dictionary", "name": "The Whole Dictionary",
         "blurb": "Change one letter and you change with it: horse, house, mouse, moose, goose. Then run along the top "
                  "of the longest word in the book. All 29 letters.",
         "twist": "One letter at a time: horse, house, mouse, moose, goose: be the right word",
         "difficulty": 5, "stars": [4000, 21000, 65000]},
    ],
}

#: A book's cover, with a ribbon in it.
FAMILY = ("pk_page_turner", {"mesh": "rbox", "plate_size": [0.98, 1.16, 0.14], "face": "#2e3a8c", "face_r": 0.34,
                             "ribbon": "#e2412e", "wing": "#fff6e0", "wing_mesh": "wing"})

BADGES = [
    ("pt_bookworm", "Bookworm", "pt_pages", [50, 300, 1200, 4000, 12000, 40000],
     ["Skimmer", "Page Flicker", "Bookworm", "Library Regular", "Speed Reader", "Has Read Everything"],
     "Every page you run through in Page Turner, one after another.", "em_pt_worm", "pages"),
    ("pt_flip_side", "The Flip Side", "pt_flips", [25, 200, 800, 2500, 8000, 25000],
     ["Turner", "Flipper", "Two-Sided", "Double Agent", "Plot Twister", "The Other Telling"],
     "Walls you talked round by telling the story the other way.", "em_pt_flip", "walls flipped"),
    ("pt_cliffhanger", "Cliffhanger", "pt_cliffs", [5, 50, 200, 750, 2500, 8000],
     ["Close Shave", "Last Minute", "Nail-Biter", "Edge of the Seat", "Heart Stopper", "To Be Continued"],
     "Saved yourself with less than a third of a second to spare.", "em_pt_cliff", "Cliffhangers"),
    ("pt_spelling_bee", "Spelling Bee", "pt_words", [3, 25, 100, 400, 1200, 4000],
     ["Sounding It Out", "Good Speller", "Spelling Bee", "Queen Bee", "Wordsmith", "Word Perfect"],
     "Words you spelled until they came true.", "em_pt_bee", "words"),
    ("pt_dictionary", "Walking Dictionary", "pt_found", [5, 15, 30, 50, 65, 80],
     ["First Words", "Chatterbox", "Good Vocabulary", "Long Words", "Professor", "The Whole Dictionary"],
     "How much of the Dictionary you have been, right letters and wrong.", "em_pt_dictionary", "different words",
     {"mode": "max"}),
    ("pt_back_cover", "Back Cover", "pt_books", [1, 5, 20, 60, 150, 400],
     ["Finished One", "Could Not Put It Down", "Page Turner", "Torch Under the Covers", "Up All Night",
      "The End of The End"],
     "Got to the back cover before THE END got to you.", "em_pt_cover", "books finished"),
    ("pt_not_the_end", "Not The End", "pt_escapes", [1, 5, 20, 60, 150, 400],
     ["Phew", "Not Today", "Slippery", "Dry Socks", "Inkproof", "Never The End"],
     "Had THE END breathing down your neck, and got away.", "em_pt_escape", "escapes"),
    ("pt_golden_page", "The Golden Page", "pt_gold", [1, 3, 6, 10, 13, 16],
     ["Lucky Find", "Nosy", "Snooper", "Secret Reader", "Treasure Nose", "Found Them All"],
     "Golden Noogers found between the lines, one in every book.", "em_pt_gold", "Golden Noogers"),
]

#: pt_gold is counted from one mark a book, so finding him twice counts once.
DERIVED = {"pt_gold": "pt_gold_"}
