"""frontline — the dirty-data-to-running-thing loop, small on purpose.

The historical model (stalingrad-combat-model) is validated but static. This is its live
companion: pull messy, changing, third-party conflict data (ACLED events; ISW/CTP front-line
layers), normalise it defensively, bin it onto a lattice, and emit a scenario the combat
engine loads. The value demonstrated is the loop, not the analysis: every upstream is treated
as hostile input, every demo path works offline from committed samples, and the output states
plainly that it is an uncalibrated pipeline demonstration, not a model of the war.
"""

__version__ = "0.1.0"
