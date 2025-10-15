import cv2
import numpy as np

class HSVMaskApp:
    def __init__(self, source, photo: bool = False):
        self.photo = photo

        if photo:
            self.src = cv2.imread(source)
        else:
            self.cap = cv2.VideoCapture(source)

        cv2.namedWindow("Trackbars", cv2.WINDOW_NORMAL)

        # Create trackbars for Hue, Saturation, Value ranges
        cv2.createTrackbar("H Min", "Trackbars", 0, 179, self.nothing)
        cv2.createTrackbar("H Max", "Trackbars", 179, 179, self.nothing)
        cv2.createTrackbar("S Min", "Trackbars", 0, 255, self.nothing)
        cv2.createTrackbar("S Max", "Trackbars", 255, 255, self.nothing)
        cv2.createTrackbar("V Min", "Trackbars", 0, 255, self.nothing)
        cv2.createTrackbar("V Max", "Trackbars", 255, 255, self.nothing)

    def nothing(self, x):
        pass

    def run(self):
        while True:
            if not self.photo:
                ret, frame = self.cap.read()
                if not ret:
                    break
            else:
                frame = self.src.copy()

            while cv2.waitKey(1) & 0xFF != ord('n'):
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

                h_min = cv2.getTrackbarPos("H Min", "Trackbars")
                h_max = cv2.getTrackbarPos("H Max", "Trackbars")
                s_min = cv2.getTrackbarPos("S Min", "Trackbars")
                s_max = cv2.getTrackbarPos("S Max", "Trackbars")
                v_min = cv2.getTrackbarPos("V Min", "Trackbars")
                v_max = cv2.getTrackbarPos("V Max", "Trackbars")

                lower = np.array([h_min, s_min, v_min])
                upper = np.array([h_max, s_max, v_max])

                mask = cv2.inRange(hsv, lower, upper)
                result = cv2.bitwise_and(frame, frame, mask=mask)
                result = cv2.bitwise_and(hsv, hsv, mask=mask)

                cv2.imshow('Trackbars', cv2.hconcat([frame, result]))

        self.cap.release()
        cv2.destroyAllWindows()

    def update(self, frame):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        h_min = cv2.getTrackbarPos("H Min", "Trackbars")
        h_max = cv2.getTrackbarPos("H Max", "Trackbars")
        s_min = cv2.getTrackbarPos("S Min", "Trackbars")
        s_max = cv2.getTrackbarPos("S Max", "Trackbars")
        v_min = cv2.getTrackbarPos("V Min", "Trackbars")
        v_max = cv2.getTrackbarPos("V Max", "Trackbars")

        lower = np.array([h_min, s_min, v_min])
        upper = np.array([h_max, s_max, v_max])

        mask = cv2.inRange(hsv, lower, upper)
        result = cv2.bitwise_and(frame, frame, mask=mask)
        result = cv2.bitwise_and(hsv, hsv, mask=mask)

        cv2.imshow('Trackbars', cv2.hconcat([frame, result]))
        cv2.waitKey(1)



if __name__ == "__main__":
    app = HSVMaskApp('abc.mp4')
    app.run()

