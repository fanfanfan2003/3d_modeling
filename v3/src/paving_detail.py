"""The street and its inset paving. Other pieces are in mall_detail.py."""
from mall_paving import pavement

REPLACE = ('12 · 步行街',)


def build(g,year):
    pavement(g,year)
