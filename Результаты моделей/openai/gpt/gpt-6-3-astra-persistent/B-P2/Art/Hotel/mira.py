from bathing import *
def build(level):
    g=Rooms(level)
    floors(g);risers(g);rooms(g);furnish(g);rooftop(g);elevation(g);drive(g);interior(g);pool(g);recommendations(g)
    return g
