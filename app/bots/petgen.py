"""Pets for bots: the Bots Zone's "Arrive with a pet" chance, and "Shuffle pets".

A bot's pet is stored exactly as a player's is (app/models/pets.py), so
everything that draws or runs a pet -- the profile preview, the thumbnails,
the game hosts, the pet AI in a world (static/js/game/pets.js) -- treats her
the same way:

  * an inventory row for her species item (``pet_fern`` ...), bought on the
    market like any other, and one for each piece of her outfit
  * her ``pets`` row: name, six colours, persona tags and what she wears
  * a ``pet_care`` row, so her needs and her bond are those of a pet who
    has been looked after for as long as she has been owned
  * ``avatars.pet``, which makes her the one following her owner about

Every pet is designed afresh, so no two are alike:

  * the species is weighted by what the owner could afford (an Epic pet
    costs more than twice a Fern) and by the owner's persona
  * a name nobody's pet already has, from a long list of pet names, then
    with a title, then with a little variation once those run out
  * one of five colour schemes -- her species' own colours with a personal
    touch, an analogous scheme, a contrasting one, a single family in two
    shades, or one bright colour against a neutral -- built only from the
    colours the pet editor offers, and never a look another pet already has
  * one to three persona tags that fit together (never Shy and a Show-off,
    never Sleepy and Energetic), nudged by the owner's own persona
  * an outfit of none to four pieces from the pet wardrobe, more for a
    fashionable owner or a "Pet lover"
"""
from __future__ import annotations

import json
import random
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

from .. import db
from ..models import pet_care as care_model
from ..models import pets as pet_model

# ----------------------------------------------------------------- names
NAMES = [
    # garden and wood
    "Pip", "Moss", "Clover", "Hazel", "Juniper", "Willow", "Maple", "Poppy",
    "Daisy", "Sprout", "Basil", "Olive", "Acorn", "Bramble", "Ivy", "Holly",
    "Thistle", "Briar", "Rowan", "Sorrel", "Tansy", "Yarrow", "Bluebell",
    "Primrose", "Marigold", "Tulip", "Peony", "Lotus", "Lily", "Iris", "Violet",
    "Rosie", "Sage", "Wren", "Robin", "Finch", "Lark", "Pebble", "Puddle",
    # kitchen
    "Biscuit", "Cookie", "Muffin", "Waffle", "Pudding", "Toffee", "Mocha",
    "Latte", "Boba", "Peaches", "Plum", "Cherry", "Kiwi", "Mango", "Lychee",
    "Yuzu", "Sesame", "Tofu", "Dumpling", "Noodle", "Nori", "Wasabi",
    "Ginger", "Cinnamon", "Nutmeg", "Pepper", "Honey", "Caramel", "Truffle",
    "Praline", "Taffy", "Gumdrop", "Jellybean", "Marshmallow", "Sprinkles",
    "Cupcake", "Pancake", "Crumpet", "Scone", "Bagel", "Pretzel", "Nacho",
    "Pickle", "Bean", "Pumpkin", "Turnip", "Radish", "Peanut", "Cashew",
    "Macaron", "Sorbet", "Gelato", "Churro", "Bonbon", "Fudge", "Brownie",
    # sky and weather
    "Nova", "Stella", "Comet", "Cosmo", "Astra", "Orbit", "Nebula", "Aurora",
    "Skye", "Rain", "Storm", "Misty", "Frost", "Snowy", "Sunny", "Dawn",
    "Dusk", "Twilight", "Breeze", "Cloud", "Drizzle", "Rainbow", "Zephyr",
    "Starla", "Celeste", "Halo", "Meteor", "Eclipse", "Solstice", "Equinox",
    # sparkle and tech
    "Pixie", "Fizz", "Sparkle", "Glimmer", "Twinkle", "Blink", "Zippy",
    "Bolt", "Volt", "Byte", "Chip", "Widget", "Gizmo", "Sprocket", "Rivet",
    "Glitch", "Patch", "Beep", "Boop", "Zap", "Fuse", "Echo", "Static",
    # gems
    "Ruby", "Opal", "Pearl", "Jade", "Amber", "Topaz", "Onyx", "Garnet",
    "Coral", "Indigo", "Saffron", "Jasper", "Beryl", "Citrine", "Agate",
    # little words
    "Button", "Bubbles", "Squeak", "Wiggles", "Tumble", "Hopscotch",
    "Doodle", "Scribble", "Sketch", "Dot", "Penny", "Tilly", "Milly",
    "Winnie", "Hattie", "Goldie", "Dottie", "Pippa", "Tess", "Ziggy",
    "Juno", "Freya", "Sprite", "Wisp", "Nibbles", "Snickers", "Tinker",
    "Bumble", "Fable", "Riddle", "Sonnet", "Ballad", "Lullaby", "Melody",
    "Harmony", "Jingle", "Rascal", "Scamp", "Biscotti", "Noodles", "Kip",
    # short and sweet
    "Kiki", "Lulu", "Mimi", "Coco", "Nana", "Yuki", "Hana", "Sora", "Rin",
    "Miko", "Momo", "Kumo", "Hoshi", "Tsuki", "Aiko", "Nami", "Suki", "Bijou",
    "Belle", "Fifi", "Zuzu", "Bibi", "Tiki", "Lola", "Gigi", "Remi", "Ollie",
    "Roo", "Teddy", "Mabel", "Clementine", "Matilda", "Beatrix", "Ottilie",
]
TITLES = ["Little", "Lady", "Miss", "Sir", "Captain", "Princess", "Lord",
          "Professor", "Doctor", "Agent", "Baby", "Queen", "Duchess", "Chief",
          "Madame", "Auntie", "Super", "Tiny", "Mega", "Lil"]
ENDINGS = ["ie", "y", "kins", "bean", "belle", "bun", "pop", "boo"]
ROMAN = ["II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

# ----------------------------------------------------------------- colours
# Only the editor's palette (app/models/catalog.py BODY_PALETTE) and each
# species' own colours -- the two things Edit Pet accepts.
FAMILIES: Dict[str, List[str]] = {
    "sun": ["#f5cd30", "#f0b47b", "#f3cf9b"],
    "fire": ["#d3592b", "#c4281c", "#ff1b1b"],
    "pink": ["#ff98dc", "#ff5f9e"],
    "violet": ["#6b327c", "#a75fd1"],
    "sea": ["#0d69ac", "#0b3b7a", "#b4d2e4", "#6c81a5", "#008f9c"],
    "leaf": ["#4b974b", "#287f47", "#a4bd47", "#27462d"],
    "earth": ["#7c503a", "#40292a", "#d7c59a", "#cc8e69"],
    "mono": ["#f2f3f3", "#c8cbcd", "#a3a2a5", "#6d6e6c", "#1b2a35"],
}
NEIGHBOURS = {"sun": ["fire", "leaf", "earth"], "fire": ["sun", "pink", "earth"],
              "pink": ["fire", "violet"], "violet": ["pink", "sea"],
              "sea": ["violet", "leaf"], "leaf": ["sea", "sun", "earth"],
              "earth": ["sun", "fire", "leaf"], "mono": ["sea", "violet", "pink"]}
OPPOSITE = {"sun": ["violet", "sea"], "fire": ["sea", "leaf"], "pink": ["leaf", "sea"],
            "violet": ["sun", "leaf"], "sea": ["fire", "sun"], "leaf": ["pink", "violet"],
            "earth": ["sea", "violet"], "mono": ["fire", "pink", "sun"]}
HAIR_FAMILIES = {"sun": 1.0, "fire": 1.1, "pink": 1.0, "violet": 0.9, "sea": 1.0,
                 "leaf": 0.9, "earth": 0.9, "mono": 0.7}
AFFINITY = {"fern": ["leaf", "sun"], "ember": ["fire", "sun"], "luna": ["violet", "sea"],
            "mochi": ["pink", "mono"], "pixel": ["sea", "violet"]}
ACCENTS = ["#f5cd30", "#f2f3f3", "#ff98dc", "#a4bd47", "#b4d2e4", "#f0b47b",
           "#008f9c", "#ff5f9e", "#a75fd1"]
EYES = ["#0d69ac", "#008f9c", "#4b974b", "#a4bd47", "#a75fd1", "#6b327c",
        "#ff5f9e", "#c4281c", "#d3592b", "#f5cd30", "#7c503a", "#b4d2e4"]
# Pixel's eyes are LEDs: only the bright ones light up properly
LED_EYES = ["#008f9c", "#b4d2e4", "#a4bd47", "#ff98dc", "#f5cd30", "#f2f3f3", "#ff5f9e"]
LEGS = [("#1b2a35", 3.0), ("#f2f3f3", 1.6), ("#6d6e6c", 1.3), ("#c8cbcd", 0.8),
        ("#40292a", 0.8)]
SKINS = [("#f3cf9b", 1.0), ("#f0b47b", 1.0), ("#cc8e69", 1.2), ("#d7c59a", 0.6),
         ("#7c503a", 1.0)]
SCHEMES = [("signature", 22), ("analogous", 34), ("contrast", 24), ("mono", 12),
           ("neutral", 8)]

# ------------------------------------------------------------ persona tags
CONFLICTS = {frozenset(p) for p in (("shy", "showoff"), ("shy", "chatty"),
                                    ("sleepy", "energetic"), ("sleepy", "playful"),
                                    ("clingy", "curious"))}

# --------------------------------------------------------------- wardrobe
SLOT_WEIGHT = {"pet_hat": 1.4, "pet_top": 1.0, "pet_neck": 0.9, "pet_face": 0.8,
               "pet_back": 0.8, "pet_pin": 0.7}
RARITY_WEIGHT = {"common": 4.0, "uncommon": 3.0, "rare": 1.6, "epic": 0.8, "legendary": 0.4}


def _weighted(rng: random.Random, pairs: Sequence[Tuple[Any, float]]) -> Any:
    total = sum(max(0.0, w) for _v, w in pairs)
    if total <= 0:
        return pairs[0][0]
    pick = rng.random() * total
    for value, weight in pairs:
        pick -= max(0.0, weight)
        if pick <= 0:
            return value
    return pairs[-1][0]


def species_item_ids() -> List[str]:
    return [pet_model.SPECIES[k]["item_id"] for k in pet_model.SPECIES_ORDER]


def all_item_ids() -> List[str]:
    """Every item a pet is or wears (the species and the whole wardrobe)."""
    return [it["id"] for it in pet_model.ITEMS]


def cosmetics() -> List[Dict[str, Any]]:
    return [it for it in pet_model.ITEMS if it["slot"] in pet_model.COSMETIC_SLOTS]


# ------------------------------------------------------------------ design
def _species(rng: random.Random, traits: Dict[str, float], tags: Sequence[str]) -> str:
    wealth = float(traits.get("wealth", 0.5))
    weights = []
    for key in pet_model.SPECIES_ORDER:
        rarity = pet_model.SPECIES[key]["rarity"]
        w = {"fern": 1.25, "ember": 1.0, "mochi": 1.0, "luna": 0.8, "pixel": 0.8}[key]
        if rarity == "epic":
            w *= 0.55 + wealth * 1.3
        elif rarity == "rare":
            w *= 0.8 + wealth * 0.6
        # a little of the owner in the choice
        if key == "luna" and float(traits.get("night", 0)) > 0.35:
            w *= 1.4
        if key == "ember" and (float(traits.get("aggression", 0.5)) > 0.65
                               or float(traits.get("chaos", 0)) > 0.2):
            w *= 1.35
        if key == "pixel" and (float(traits.get("explore", 0.2)) > 0.35
                               or float(traits.get("skill", 0.5)) > 0.7):
            w *= 1.3
        if key == "mochi" and (float(traits.get("kindness", 0.5)) > 0.65
                               or float(traits.get("social", 0.5)) > 0.65):
            w *= 1.3
        weights.append((key, w))
    return _weighted(rng, weights)


def _name(rng: random.Random, taken: Set[str]) -> str:
    banned = {s["name"].lower() for s in pet_model.SPECIES.values()}

    def free(name: str) -> bool:
        return (len(name) <= pet_model.NAME_MAX and name.lower() not in taken
                and name.lower() not in banned)

    pool = NAMES[:]
    rng.shuffle(pool)
    for name in pool:
        if free(name):
            return name
    for _ in range(80):
        base = rng.choice(NAMES)
        title = rng.choice(TITLES)
        name = "%s %s" % (title, base)
        if free(name):
            return name
        ending = rng.choice(ENDINGS)
        stem = base[:-1] if base[-1:] in "aeiouy" and len(base) > 3 else base
        name = (stem + ending).capitalize()
        if free(name):
            return name
    for base in pool:
        for numeral in ROMAN:
            name = "%s %s" % (base, numeral)
            if free(name):
                return name
    return "%s %d" % (rng.choice(NAMES)[:10], rng.randint(10, 9999))


def _family_colour(rng: random.Random, family: str, avoid: Sequence[str] = ()) -> str:
    choices = [c for c in FAMILIES[family] if c not in avoid] or FAMILIES[family]
    return rng.choice(choices)


def _colours(rng: random.Random, species: str) -> Tuple[Dict[str, str], str]:
    base = dict(pet_model.SPECIES[species]["colors"])
    scheme = _weighted(rng, SCHEMES)
    skin = base["skin"] if rng.random() < 0.7 else _weighted(rng, SKINS)
    if scheme == "signature":
        out = dict(base)
        out["skin"] = skin
        # her species' look with a personal touch or two
        for key in rng.sample(["accent", "eyes", "outfit", "legs", "hair"], rng.choice([1, 2, 2, 3])):
            if key == "accent":
                out[key] = rng.choice([c for c in ACCENTS if c != out["outfit"]])
            elif key == "eyes":
                out[key] = rng.choice(LED_EYES if species == "pixel" else EYES)
            elif key == "legs":
                out[key] = _weighted(rng, LEGS)
            else:
                fam = rng.choice(AFFINITY[species] + list(NEIGHBOURS[AFFINITY[species][0]]))
                out[key] = _family_colour(rng, fam, avoid=[out["skin"]])
    else:
        if rng.random() < 0.45:
            hair_family = rng.choice(AFFINITY[species])
        else:
            hair_family = _weighted(rng, list(HAIR_FAMILIES.items()))
        hair = _family_colour(rng, hair_family, avoid=[skin])
        if scheme == "analogous":
            outfit = _family_colour(rng, rng.choice(NEIGHBOURS[hair_family] + [hair_family]),
                                    avoid=[hair])
        elif scheme == "contrast":
            outfit = _family_colour(rng, rng.choice(OPPOSITE[hair_family]), avoid=[hair])
        elif scheme == "mono":
            outfit = _family_colour(rng, hair_family, avoid=[hair])
        else:   # "neutral": one bright colour against black, white or stone
            outfit = _family_colour(rng, "mono", avoid=[hair])
        accent_pool = [c for c in ACCENTS if c not in (hair, outfit)]
        if scheme == "mono":
            accent_pool = [c for c in ("#f2f3f3", "#f5cd30") if c not in (hair, outfit)] or accent_pool
        accent = rng.choice(accent_pool)
        eyes_pool = LED_EYES if species == "pixel" else EYES
        eyes = rng.choice([c for c in eyes_pool if c not in (skin, hair)] or eyes_pool)
        legs = _weighted(rng, [(c, w) for c, w in LEGS if c != outfit] or LEGS)
        out = {"hair": hair, "outfit": outfit, "accent": accent, "eyes": eyes,
               "legs": legs, "skin": skin}
    # readable faces: eyes and hair never vanish into the skin
    if out["eyes"] == out["skin"]:
        out["eyes"] = rng.choice([c for c in (LED_EYES if species == "pixel" else EYES)
                                  if c != out["skin"]])
    if out["hair"] == out["skin"]:
        out["hair"] = _family_colour(rng, rng.choice(AFFINITY[species]), avoid=[out["skin"]])
    return pet_model.clean_colors(out, pet_model.SPECIES[species]), scheme


def _tags(rng: random.Random, species: str, traits: Dict[str, float]) -> List[str]:
    weights = {t: 1.0 for t in pet_model.TAG_ORDER}
    for t in pet_model.SPECIES[species]["tags"]:
        weights[t] *= 1.7
    nudges = [
        ("chatty", 0.6, ["chatty"], 2.0), ("aggression", 0.65, ["feisty", "brave"], 1.8),
        ("social", 0.65, ["cheerful", "playful"], 1.6), ("kindness", 0.65, ["loyal", "clingy"], 1.5),
        ("explore", 0.4, ["curious"], 1.8), ("chaos", 0.2, ["clumsy", "energetic"], 1.7),
        ("fashion", 0.6, ["showoff"], 1.8),
    ]
    for trait, at, tags, factor in nudges:
        if float(traits.get(trait, 0)) > at:
            for t in tags:
                weights[t] *= factor
    if float(traits.get("activity", 0.5)) < 0.35:
        weights["sleepy"] *= 1.6
        weights["dreamy"] *= 1.6
    count = _weighted(rng, [(3, 60), (2, 28), (1, 12)])
    out: List[str] = []
    while len(out) < count:
        options = [(t, w) for t, w in weights.items()
                   if t not in out and not any(frozenset((t, o)) in CONFLICTS for o in out)]
        if not options:
            break
        out.append(_weighted(rng, options))
    return out


def _outfit(rng: random.Random, traits: Dict[str, float], lover: bool) -> List[str]:
    fashion = float(traits.get("fashion", 0.4))
    collector = float(traits.get("collector", 0.3))
    wealth = float(traits.get("wealth", 0.5))
    expected = 0.5 + 1.5 * fashion + 0.6 * collector + (0.9 if lover else 0.0)
    pieces = max(0, min(4, int(round(rng.gauss(expected, 0.9)))))
    by_slot: Dict[str, List[Dict[str, Any]]] = {}
    for it in cosmetics():
        by_slot.setdefault(it["slot"], []).append(it)
    slots = [s for s in pet_model.COSMETIC_SLOTS if by_slot.get(s)]
    chosen: List[str] = []
    for _ in range(pieces):
        options = [(s, SLOT_WEIGHT.get(s, 1.0)) for s in slots if s not in chosen]
        if not options:
            break
        chosen.append(_weighted(rng, options))
    out = []
    for slot in chosen:
        items = by_slot[slot]
        pick = _weighted(rng, [(it, RARITY_WEIGHT.get(it.get("rarity", "common"), 1.0)
                                * (1.0 + (wealth if it.get("rarity") in ("rare", "epic") else 0)))
                               for it in items])
        out.append(pick["id"])
    return out


def _look_key(species: str, colours: Dict[str, str]) -> str:
    return species + ":" + ",".join(colours[k] for k in pet_model.COLOR_KEYS)


def taken() -> Tuple[Set[str], Set[str]]:
    """The names every pet already has (anybody's), and the looks every
    bot's pet already has -- so a new one repeats neither."""
    names: Set[str] = set()
    looks: Set[str] = set()
    for row in db.query("SELECT p.name, p.colors, i.item_id, u.is_bot FROM pets p"
                        " JOIN inventory i ON i.id=p.inv_id JOIN users u ON u.id=p.user_id"):
        name = str(row["name"] or "").strip().lower()
        if name:
            names.add(name)
        species = pet_model.SPECIES_BY_ITEM.get(row["item_id"])
        if species and int(row["is_bot"] or 0):
            try:
                colours = pet_model.clean_colors(json.loads(row["colors"] or "{}"), species)
                looks.add(_look_key(species["id"], colours))
            except Exception:
                pass
    return names, looks


def design(rng: random.Random, traits: Optional[Dict[str, float]] = None,
           tags: Sequence[str] = (), names: Optional[Set[str]] = None,
           looks: Optional[Set[str]] = None) -> Dict[str, Any]:
    """A new pet, from scratch.  ``names`` and ``looks`` are the ones already
    taken; the new pet's are added to them, so a batch never repeats itself."""
    traits = traits or {}
    names = names if names is not None else set()
    looks = looks if looks is not None else set()
    lover = "pets" in set(tags or ())
    species = _species(rng, traits, tags)
    for _attempt in range(12):
        colours, scheme = _colours(rng, species)
        key = _look_key(species, colours)
        if key not in looks:
            break
    looks.add(key)
    name = _name(rng, names)
    names.add(name.lower())
    return {
        "species": species,
        "item_id": pet_model.SPECIES[species]["item_id"],
        "name": name,
        "colors": colours,
        "scheme": scheme,
        "tags": _tags(rng, species, traits),
        "outfit": _outfit(rng, traits, lover),
        "lover": lover,
    }


def price(pet: Dict[str, Any]) -> int:
    """What the pet and her outfit cost on the market."""
    total = int(pet_model.SPECIES[pet["species"]]["price"])
    for item_id in pet.get("outfit") or []:
        total += int(pet_model.ITEMS_BY_ID[item_id]["price"])
    return total


# ------------------------------------------------------------------ write
def write(conn, uid: int, pet: Dict[str, Any], acquired_at: int, now: int,
          next_serial: Callable[[str], int], rng: random.Random) -> int:
    """Store ``pet`` for bot ``uid`` inside the caller's transaction, make her
    the active pet, and return her inventory id."""
    cur = conn.execute(
        "INSERT INTO inventory(user_id,item_id,tier,effect,serial,acquired_at,source)"
        " VALUES(?,?,'normal','',?,?,'market')",
        (uid, pet["item_id"], next_serial(pet["item_id"]), acquired_at))
    inv_id = int(cur.lastrowid)
    equipped: Dict[str, int] = {}
    for item_id in pet.get("outfit") or []:
        slot = pet_model.ITEMS_BY_ID[item_id]["slot"]
        when = min(now, acquired_at + rng.randint(0, 86400 * 30))
        piece = conn.execute(
            "INSERT INTO inventory(user_id,item_id,tier,effect,serial,acquired_at,source)"
            " VALUES(?,?,'normal','',?,?,'market')",
            (uid, item_id, next_serial(item_id), when))
        equipped[slot] = int(piece.lastrowid)
    conn.execute(
        "INSERT OR REPLACE INTO pets(inv_id,user_id,name,colors,tags,equipped,updated_at)"
        " VALUES(?,?,?,?,?,?,?)",
        (inv_id, uid, pet["name"], json.dumps(pet["colors"], separators=(",", ":")),
         json.dumps(pet["tags"]), json.dumps(equipped, separators=(",", ":")), now))
    # how she is doing: looked after, and as close to her owner as the time
    # they have had together allows (a Pet lover more so)
    days = max(0.0, (now - acquired_at) / 86400.0)
    bond = int(min(care_model.MILESTONES[-1]["at"] + 200,
                   days * rng.uniform(1.5, 8.0) * (1.7 if pet.get("lover") else 1.0)))
    needs = {k: round(rng.uniform(52.0, 96.0), 1) for k in care_model.NEEDS}
    conn.execute(
        "INSERT OR REPLACE INTO pet_care(inv_id,user_id,fullness,happiness,energy,cleanliness,"
        "settled_at,napping_since,bond,bond_day,bond_today,greeted_day,streak,cooldowns,counts,"
        "created_at) VALUES(?,?,?,?,?,?,?,0,?,0,0,0,?,'{}','{}',?)",
        (inv_id, uid, needs["fullness"], needs["happiness"], needs["energy"],
         needs["cleanliness"], now, bond, rng.randint(0, 6) if days > 7 else 0, acquired_at))
    conn.execute("UPDATE avatars SET pet=?, updated_at=? WHERE user_id=?", (inv_id, now, uid))
    return inv_id


def clear(conn, uid: int) -> int:
    """Take every pet (and everything pets wear) away from bot ``uid``,
    inside the caller's transaction; returns how many pets she had."""
    ids = all_item_ids()
    marks = ",".join("?" * len(ids))
    rows = conn.execute("SELECT id, item_id FROM inventory WHERE user_id=? AND item_id IN (%s)"
                        % marks, [uid] + ids).fetchall()
    if not rows:
        conn.execute("UPDATE avatars SET pet=0 WHERE user_id=? AND pet<>0", (uid,))
        return 0
    inv_ids = [int(r["id"]) for r in rows]
    had = sum(1 for r in rows if r["item_id"] in pet_model.SPECIES_BY_ITEM)
    marks = ",".join("?" * len(inv_ids))
    conn.execute("DELETE FROM pet_care WHERE inv_id IN (%s)" % marks, inv_ids)
    conn.execute("DELETE FROM pets WHERE inv_id IN (%s)" % marks, inv_ids)
    conn.execute("DELETE FROM inventory WHERE id IN (%s)" % marks, inv_ids)
    conn.execute("UPDATE avatars SET pet=0, updated_at=? WHERE user_id=?", (int(time.time()), uid))
    return had


def census() -> Dict[str, int]:
    """How many bots there are, and how many have a pet following them."""
    row = db.query_one(
        "SELECT COUNT(*) AS bots, SUM(CASE WHEN a.pet>0 THEN 1 ELSE 0 END) AS with_pet"
        " FROM users u LEFT JOIN avatars a ON a.user_id=u.id WHERE u.is_bot=1")
    bots = int((row["bots"] if row else 0) or 0)
    return {"bots": bots, "with_pet": int((row["with_pet"] if row else 0) or 0)}
