#!/usr/bin/env python3
"""battle_then_measure.py: the battle route, then measure.py while Crate Crush is on the screen."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.exit(subprocess.call([sys.executable, f'{D}/route.py', 'battle']) or subprocess.call([sys.executable, f'{D}/measure.py', '10', 'pads_update=0x800137D0', 'pad_packet_reader=0x80027B40']))
