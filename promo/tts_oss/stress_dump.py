"""Write stressed sentences (ukrainian-word-stress) to stressed.json so every engine gets the same stress front-end."""
import json, re, sys
from pathlib import Path
from ukrainian_word_stress import Stressifier
sys.path.insert(0, str(Path(__file__).parent)); from texts import ALL, sentences
st = Stressifier()
A = "\u0301"
# Manual fixes for the two front-end errors found on 24.12 (OSS engines accept forced stress marks).
FIX = {f"дванадцяти{A}": f"двана{A}дцяти", f"закі{A}нчи{A}тися": f"закі{A}нчитися"}
def stress(s):
    s = st(re.sub(r" [—–-] ", ": ", s))  # dash -> colon, as in the author's demo
    for k, v in FIX.items(): s = s.replace(k, v)
    return s
json.dump([[s, stress(s)] for s in sentences(ALL)], open(Path(__file__).parent / "stressed.json", "w"), ensure_ascii=False, indent=1)
