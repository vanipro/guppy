#!/usr/bin/env python3

import time
import cv2
import numpy as np

import rospy
from cv_bridge import CvBridge

from std_msgs.msg import Float32
from geometry_msgs.msg import Twist
from sensor_msgs.msg import CompressedImage, Image

from line_processor import Line


class PID:
    def __init__(self, kp, ki, kd, setpoint):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.setpoint = setpoint
        self.previous_error = 0
        self.integral = 0
        self.last_time = time.time()

    def update(self, current_value):
        current_time = time.time()
        dt = current_time - self.last_time
        print(dt)

        if dt < 0.1:
            return None

        dt = 1
        error = self.setpoint - current_value
        p_term = self.kp * error
        self.integral += error * dt
        i_term = self.ki * self.integral
        derivative = (error - self.previous_error) / dt
        d_term = self.kd * derivative
        output = p_term + i_term + d_term

        self.previous_error = error
        self.last_time = current_time

        if abs(output) > 0.4:
            output = 0.4 * (output / abs(output))

        return output


class LineController:
    def __init__(self):
        rospy.init_node("line_controller", anonymous=True)

        self.__pid = PID(0.05, 0, 0, 0)

        self.__liner = Line()
        self.__bridge = CvBridge()

        self.__dst_pub = rospy.Publisher("/processor_debug", Image, queue_size=10)
        self.__controller_pub = rospy.Publisher("/teleop_command", Twist, queue_size=10)

        self.__src_sub = rospy.Subscriber("/image_raw/compressed", CompressedImage, self.image_callback)
        # self.__src_sub

    def image_callback(self, msg):
        try:
            src = self.__bridge.compressed_imgmsg_to_cv2(msg, "bgr8")
        except Exception as e:
            rospy.logerr(f"CvBridge error: {e}")
            return
        setpoint, dst = self.__liner.process(src)
        angle = setpoint.value

        print(angle)

        twist = Twist()
        twist.linear.x = 0.25

        z = self.__pid.update(angle)
        print(z)
        if z is not None:
            twist.angular.z = z 
            self.__controller_pub.publish(twist)

        self.__dst_pub.publish(self.__bridge.cv2_to_imgmsg(dst, "bgr8"))

    def run(self):
        rospy.spin()


if __name__ == "__main__":
    node = LineController()
    node.run()
