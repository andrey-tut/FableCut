G=/private/tmp/claude-501/s/863625599636/scratchpad/gif
python3 $G/r.py $1 && ffmpeg -y -loglevel error -framerate 25 -i $G/$1/%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 -preset slow -movflags +faststart -an $G/au-announce-$1.mp4 && ls -la $G/au-announce-$1.mp4 && python3 - $G $1 <<'P'
import sys
from PIL import Image
G,o=sys.argv[1:]
fs=[int((i*1.7+1.1)*25) for i in range(9)]+[int((9*1.7+1.5)*25)]
s=Image.new('RGB',(5*440,2*550),'white')
for k,f in enumerate(fs): s.paste(Image.open(f'{G}/{o}/{f:04d}.jpg').resize((432,540)),((k%5)*440,(k//5)*550))
s.save(f'{G}/sheet-{o}.png')
P
