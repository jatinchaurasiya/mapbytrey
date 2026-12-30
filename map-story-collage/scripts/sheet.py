import sys, numpy as np, cv2, mapscene as ms
from lib import IS_VERTICAL

ms.setup()
fr = [int(x) for x in sys.argv[1].split(",")]
tw, th = (360, 640) if IS_VERTICAL else (640, 360)
cols = 6 if IS_VERTICAL else 3
tiles = []
for f in fr:
    im = cv2.cvtColor(ms.frame(f), cv2.COLOR_RGB2BGR)
    im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(im, str(f), (10, th - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 0, 255), 2)
    tiles.append(im)
while len(tiles) % cols:
    tiles.append(np.full_like(tiles[0], 255))
rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
cv2.imwrite(sys.argv[2], np.vstack(rows))
