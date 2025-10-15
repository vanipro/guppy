import cv2 
import numpy as np

from hsv import HSVMaskApp


YELLOW = (
    np.array([10, 60, 150]),
    np.array([40, 255, 255]),
)

GREEN = (
    np.array([30, 95, 110]),
    np.array([75, 175, 195]),
)

RED = (
    np.array([0, 100, 120]),
    np.array([50, 255, 165]),
)


def process(src):
    hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)

    rmask = cv2.inRange(hsv, *RED)
    gmask = cv2.inRange(hsv, *GREEN)
    ymask = cv2.inRange(hsv, *YELLOW)

    mask = rmask ^ gmask ^ ymask
    dst = cv2.bitwise_and(src, src, mask=mask)

    result = -1

    def cnt_filter(x):
        _, _, h, w = cv2.boundingRect(x)
        return 5000 > cv2.contourArea(x) > 700
               # abs(h - w) < (h + w) // 2 * 0.5 and \
               # h < 100 and w < 100

    cont = None
    for c, mask in zip(['r', 'g', 'y'], [rmask, gmask, ymask]):
        cv2.erode(mask, np.ones(3), mask)
        cv2.dilate(mask, np.ones(3), mask)
        contours = list(filter(cnt_filter, cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]))
        contours = list(map(lambda x: cv2.approxPolyDP(x, 0.03 * cv2.arcLength(x, True), True), contours))

        if not len(contours):
            continue

        conts = sorted(contours, key=cv2.contourArea, reverse=True)
        for cont in conts: 
            ptcnt = len(cont)
            print(cv2.contourArea(cont), ptcnt)

            if c == 'r' and ptcnt == 3:
                result = 3
                cv2.drawContours(dst, [cont], -1, (0, 255, 0), 2)
                break
            elif c == 'g' and ptcnt == 4:
                result = 4
                cv2.drawContours(dst, [cont], -1, (0, 255, 0), 2)
                break
            elif c == 'y' and ptcnt > 4 and cv2.isContourConvex(cont): 
                result = 69
                cv2.drawContours(dst, [cont], -1, (0, 255, 0), 2)
                break

    if result == -1:
        print('res none')
        return None 
 

    print(result)
    cv2.imshow('mask', mask)

    return dst


if __name__ == '__main__':
    import os 

    _break = False
    for root, _, files in os.walk('photos'):
        if _break: 
            break
        for file in files:
            path = os.path.join(root, file)
            print(path)

            try:
                src = cv2.imread(path)
                
                
                try:
                    # app = HSVMaskApp(path)
                    # app.run()
                    dst = process(src)
                    cv2.imshow('dst', cv2.hconcat([src, dst]))
                    while cv2.waitKey(1) != ord('n'):
                        pass
                except KeyboardInterrupt:
                    raise
                except: 
                    pass
            except KeyboardInterrupt:
                _break = True
                break
