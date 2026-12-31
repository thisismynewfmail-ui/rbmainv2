def build(b: Area) -> None:
    rng = random.Random(0xCA121)
    KEEP.__init__()
    b.extra.update({"weather": "moths", "accent": "#ffb83a"})
    s = Surfaces(b)
    _ground(b, s)
    _edges(b, rng)
    _square(b, s)
    _streets(b, s)
    _fronts(b, s)
    b.camera(-60.0, 40.0, -60.0, 20.0, 6.0, 20.0)
    _den(b, s)


