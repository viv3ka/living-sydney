"""DRAFT"""
from cities.trinity.clarkes import clarkes, WEST, LINK, COURT


def first_stage(): return clarkes(1885)
def finished(): return clarkes(1903)
def with_link(): return clarkes(1935)


PAST = [(1883, WEST, first_stage, 'the first stage, its west end not yet built'),
        (WEST, LINK, finished, 'finished, with one low floor at the west end'),
        (LINK, COURT, with_link, 'the west end given its upper floor')]
