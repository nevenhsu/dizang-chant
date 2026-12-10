# timing.py : line layout shared by psola2 / psola4ji / intro_nat.
#   loop  : 12 lines of 1.2 s (3 cycles of 4.8 s)
#   intro : first 5 lines slower (vowels take the extra time), then 2 normal lines; set INTRO=1
import os,numpy as np
LINE=1.2; FILL=1.08
PROP=np.array([0.22,0.31,0.20,0.27])            # syllable share of the sung part
INTRO_DUR=[2.0,1.7,1.5,1.35,1.25]; INTRO_NORM=2
W=np.array([0.20,0.30,0.15,0.35])               # share of the extra time per syllable (薩, 藏 sustain most)
def lines(intro=None):
    """list of (start_s, melody_line 0-3, syllable durations[4]); breath 0.12 s at the end of every line"""
    intro=os.environ.get("INTRO")=="1" if intro is None else intro
    durs=INTRO_DUR+[LINE]*INTRO_NORM if intro else [LINE]*12
    od=PROP/PROP.sum()*FILL; out=[]; t=0.0
    for L,d in enumerate(durs):
        out.append((t,L%4,od+(d-LINE)*W)); t+=d
    return out
def total(intro=None): l=lines(intro); return l[-1][0]+LINE+(l[-1][2].sum()-FILL)
