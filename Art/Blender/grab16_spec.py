"""Grab 16. Shared build, finish and test dimensions, in cm."""
limits = dict(Grab_Head=4000, Grab_Jaw=4000, Grab_JawL=4000, Grab_Hopper=3000, Grab_Rest=1050)
names = dict(Grab_Head='HANDS OFF', Grab_Jaw='SMALL CHANGE', Grab_JawL='BULK RATE',
             Grab_Hopper='LOOSE ONLY', Grab_Rest='RETURN HERE')
palette = 'bands iron blued silver black cream yellow copper works16 brass oxide16 grind number16 rubber rust name16'.split()
# Jaw coordinates below are head Y and depth below the hinge.
jaws = dict(Grab_Jaw=(75,88,143,66,6), Grab_JawL=(112,108,173,89,9))
loads = dict(Grab_Jaw=((-60,-48,-233),(60,48,-204)),
             Grab_JawL=((-96,-57,-261),(96,57,-227)))
