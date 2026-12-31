"""The newer maps' own rules, one package per world.

A map built since its world's rules were written brings what is new about it
-- its twist, an obstacle, a set piece -- in a module of its own::

    app/game/worlds/areas/<world>/<map>.py

The world loads it by name, the first time a round is set up on that map
(never when the game starts, and never for the other maps), so a map without
one plays by the world's rules as they are, and one that is still being
written can only ever trouble itself.
"""
