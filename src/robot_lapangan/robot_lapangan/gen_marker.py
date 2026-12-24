import os
import cv2

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'meshes')
ar = cv2.aruco
d = ar.getPredefinedDictionary(ar.DICT_4X4_50)
if hasattr(ar, 'generateImageMarker'):
    m = ar.generateImageMarker(d, 0, 400)
else:
    m = ar.drawMarker(d, 0, 400)
m = cv2.copyMakeBorder(m, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=255)
cv2.imwrite(os.path.join(out, 'aruco_marker.png'), m)
print('marker ditulis')
