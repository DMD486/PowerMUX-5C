"""Import a Freerouting session (.ses) into powermux5c.kicad_pcb, remove the temporary routing keepouts,
restore the isolation area rules, refill zones.

Run with KiCad's Python:  python.exe route_import.py routed.ses
Then run route_finish.py (GND stitching vias).
"""
import os
import sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux5c.kicad_pcb")

b = pcbnew.LoadBoard(PCB)
ok = pcbnew.ImportSpecctraSES(b, sys.argv[1])
print("imported SES:", ok)
print("tracks:", len([t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]),
      "vias:", len([t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]))
for z in list(b.Zones()):
    if z.GetIsRuleArea() and z.GetZoneName().startswith("routing keepout"):
        b.Remove(z)
    elif z.GetIsRuleArea() and "isolation" in z.GetZoneName():
        z.SetDoNotAllowTracks(False)   # the isolated alarm traces live here; pours and vias stay forbidden
        z.SetDoNotAllowVias(True)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
