import cv2
import numpy as np 

import math
from typing import NamedTuple
from math import atan2



LINE_HSV = (
    #np.array([5, 90, 95]),
    #np.array([40, 255, 255]),
    np.array([0, 50, 130]),
    np.array([35, 255, 255]),

)


def get_moments(cont): 
    cx, cy = -1, -1 

    moments = cv2.moments(cont)
    try:
        cx = moments['m10'] / moments['m00']
    except: pass
    try:
        cy = moments['m01'] / moments['m00']
    except:
        pass

    return map(int, [cx, cy])

def undistort(frame: np.ndarray, size: tuple=(320, 240)) -> np.ndarray:
    mtx = np.array([[739.0705242535767, 0.0, 317.68610334019644], [0.0, 756.5461506876038, 242.32676309801903], [0.0, 0.0, 1.0]], dtype=np.float32)
    dist = np.array([[-0.6833575773819257, 1.9228955301417403, -0.030587462888704134, 0.02132503043448956, -4.23251751894287]], dtype=np.float32)

    h,  w = frame.shape[:2]
    newcameramtx, roi = cv2.getOptimalNewCameraMatrix(mtx, dist, (w,h), 1, size)

    mapx, mapy = cv2.initUndistortRectifyMap(mtx, dist, None, newcameramtx, size, 5)
    dst = cv2.remap(frame, mapx, mapy, cv2.INTER_LINEAR)

    x, y, w, h = roi
    dst = dst[y:y+h, x:x+w]
    return dst

class Setpoint(NamedTuple):
    value: float = 0.0

class Line:
    def __init__(self): 
        self.__last_c = [320, 240]

        self.__stop = False
        self.__started = False

    def process(self, src: np.ndarray): 
        src = cv2.resize(src, (320, 240))
        H, W = src.shape[:2]

        mask = cv2.inRange(cv2.cvtColor(src, cv2.COLOR_BGR2HSV), *LINE_HSV)
        gray = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
        
        mask_black = np.zeros_like(gray)
        mask_black[gray < 70] = 255
        cv2.dilate(mask_black, np.ones((15, 15), np.uint8), mask_black)
        cv2.erode(mask, np.ones(1), mask)
        cv2.dilate(mask, np.ones(1), mask)
        mask = mask & mask_black

        bigmask = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)[1]
        dive = any(
            cv2.contourArea(cont) > 10000
            for cont in cv2.findContours(bigmask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)[0]
        )

        print(f"DIVE: {dive}")

        def cnt_filter(x):
            _, _, h, w = cv2.boundingRect(x)
            """
            area = cv2.contourArea(x)
            ln = cv2.arcLength(x, True)
            print('===============================================\n\n')
            print(area/ln if ln > 0 else None)
            """
            return cv2.contourArea(x) > 190# and max(h/w, w/h) > 1.6

        #contours = list(filter(lambda x: True, cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)[0]))
        contours = list(filter(cnt_filter, cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)[0]))
        contours = list(map(lambda x: cv2.approxPolyDP(x, 0.1 * cv2.arcLength(x, True), True), contours))

        cv2.drawContours(src, contours, -1, (0, 255, 0), 2)

        if not len(contours):
            return Setpoint(value=0), cv2.hconcat([src, cv2.cvtColor(bigmask, cv2.COLOR_GRAY2BGR), cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)]), dive

        contour = np.concatenate(contours)
        
        def slope(x):
            #if x[1] < 20:
                #return float('inf')
            return abs(atan2(W//2 - x[0], H//2 - x[1]))

        pt = min(contour, key=lambda x: slope(x[0]))[0]

        rad = math.atan2(W//2 - pt[0], H//2 - pt[1])
        angle = math.degrees(rad)

        cv2.circle(src, tuple(pt), 3, (0, 100, 255), -1)

        """
        top = float('inf')
        line_count = 0
        for cont in conts: 
            rect = cv2.minAreaRect(cont)

            box = cv2.boxPoints(rect).astype(int)
            cv2.drawContours(src, [box], 0, (0, 255, 0), 2)
            x, y, w, h = cv2.boundingRect(cont)

            if max(w/h, h/w) < 10.0:
                continue

            box = sorted(box, key=lambda p: p[1])
            top_pts = box[:2]

            cx = int((top_pts[0][0] + top_pts[1][0]) / 2)
            cy = int((top_pts[0][1] + top_pts[1][1]) / 2)

            if cy > H // 2:
                continue

            line_count += 1
            if not self.__started:
                self.__started = True

            if y < top: 
                top = y
                if cx != -1: self.__last_c[0] = cx
                if cy != -1: self.__last_c[1] = cy

        angle = 0
        if line_count == 0:
            self.__stop = True
        else:
            cv2.arrowedLine(src, (W // 2, H // 2), tuple(self.__last_c), (0, 255, 0), 2)
            cx, cy = self.__last_c

            rad = math.asin((H // 2 - self.__last_c[1]) / math.dist((W//2, H//2), self.__last_c))
            angle = round((math.degrees(rad) - 90) * -1, 2)
        """

        return Setpoint(
            value=round(angle, 2),
        ), cv2.hconcat([src, cv2.cvtColor(mask_black, cv2.COLOR_GRAY2BGR), cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)]), dive

    @property 
    def stop(self) -> bool:
        return self.__stop


if __name__ == '__main__':
    cap = cv2.VideoCapture('abc.mp4')
    line_controller = Line()

    while True:
        ret, frame = cap.read()

        if not ret: 
            print('not ret')
            break

        setpoint, dst = line_controller.process(frame)

        if line_controller.stop:
            while True: 
                input("Stop")
                break

        print(setpoint)
        cv2.imshow('dst', dst)
        cv2.waitKey(50)

    cap.release()
