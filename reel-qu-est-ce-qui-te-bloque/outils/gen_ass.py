"""Génère les textes du reel (titre, sous-titres, phrase finale) en ASS 1080x1920."""
import json, sys
cues=json.load(open(sys.argv[1])); out=sys.argv[2]; dur=float(sys.argv[3])
TITLE="Qu’est-ce qui te bloque ?"
CTA="Dis-moi ce qui te bloque\\Nen commentaire\\Nou en message privé."
TITLE_END=3.0
CTA_START=float(sys.argv[4]) if len(sys.argv)>4 else dur-3.5
# Couleurs ASS = &HAABBGGRR
ROSE="&H00D6C8F2&"      # rose poudré #F2C8D6 (fond du cartouche)
PRUNE="&H003A2A3E&"     # texte foncé #3E2A3A
def t(s):
    h=int(s//3600); m=int(s%3600//60); c=round((s-int(s))*100)
    sec=int(s%60)
    if c==100: sec+=1; c=0
    return f"{h}:{m:02d}:{sec:02d}.{c:02d}"
hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Titre,Inter SemiBold,66,{PRUNE},{PRUNE},{ROSE},{ROSE},0,0,0,0,100,100,0,0,3,22,0,8,120,120,250,1
Style: Fin,Inter SemiBold,56,{PRUNE},{PRUNE},{ROSE},{ROSE},0,0,0,0,100,100,0,0,3,22,0,8,120,120,250,1
Style: Sous,Inter SemiBold,60,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H64000000&,0,0,0,0,100,100,0,0,1,4,2,2,160,160,480,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[f"Dialogue: 1,{t(0)},{t(TITLE_END)},Titre,,0,0,0,,{TITLE}"]
for s,e,txt in cues:
    ev.append(f"Dialogue: 0,{t(s)},{t(e)},Sous,,0,0,0,,{txt}")
ev.append(f"Dialogue: 1,{t(CTA_START)},{t(dur+1)},Fin,,0,0,0,,{CTA}")
open(out,'w',encoding='utf-8').write(hdr+"\n".join(ev)+"\n")
