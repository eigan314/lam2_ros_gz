#!/usr/bin/env python3
"""
A ROS2 node used to control a differential drive robot with a camera,
so it follows the line in a Robotrace style track.
You may change the parameters to your liking.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist
from std_srvs.srv import Empty
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32, Bool

import numpy as np
import cv2
import cv_bridge
import math
import os
import math

# Create a bridge between ROS and OpenCV
bridge = cv_bridge.CvBridge()

## User-defined parameters: (Update these values to your liking)
# Minimum size for a contour to be considered anything
MIN_AREA = 1000.0

# Minimum size for a contour to be considered part of the track
MIN_AREA_TRACK = 10000

# Robot's nominal forward speed
LINEAR_SPEED = 0.05

# Turn controller gains (normalized error in [-1, 1])
KP_NORM = 1.0
KD_NORM = 0.4

# Low‑pass smoothing for error (0=no smooth, 1=full)
ERR_SMOOTH_ALPHA = 0.5

# Cap for angular speed to avoid excessive command saturation
ANG_Z_MAX = 1.5

# Extra boost for strong left/right turns when error is large
NEG_BOOST_THRESH = 0.25   # normalized error threshold (left side)
NEG_ERROR_BOOST = 1.35    # multiply angular command when error < -threshold
POS_BOOST_THRESH = 0.25   # normalized error threshold (right side)
POS_ERROR_BOOST = 1.20    # multiply angular command when error > +threshold

# Persistent high-error assistance (ramps up turning if large error persists)
PERSIST_ERR_THRESH = 0.45   # |normalized error| threshold
PERSIST_COUNT_MAX = 10      # cycles above threshold before extra boost
PERSIST_BOOST = 1.20        # extra multiplier once threshold persists

# Obstacle stop parameters (narrow LaserScan treated like ultrasonic)
STOP_DISTANCE = 0.3        # meters: stop if obstacle closer than this
STOP_RELEASE = 0.4         # meters: resume only after this (hysteresis)
FRONT_ARC = math.radians(15)  # +/-7.5 deg considered "front"

# If the line is completely lost, the error value shall be compensated by:
LOSS_FACTOR = 1.2

# Send messages every $TIMER_PERIOD seconds
TIMER_PERIOD = 0.06

# When about to end the track, move for ~$FINALIZATION_PERIOD more seconds
FINALIZATION_PERIOD = 4

# The maximum error value for which the robot is still in a straight line
MAX_ERROR = 30

# BGR values to filter only the selected color range (more specific to pure white)
lower_bgr_values = np.array([200, 200, 200])
upper_bgr_values = np.array([255, 255, 255])

def crop_size(height, width):
    """
    Get the measures to crop the image
    Output:
    (Height_upper_boundary, Height_lower_boundary,
     Width_left_boundary, Width_right_boundary)
    """
    ## Update these values to your liking.

    return (2*height//4, height, width//4, 3*width//4)


# Global vars. initial values
image_input = 0
error = 0
prev_error_norm = 0.0
high_err_streak = 0
min_front_range = float('inf')
# True when an obstacle is within STOP_DISTANCE (set by scan_callback)
blocked = False
just_seen_line = False
just_seen_right_mark = False
should_move = False
right_mark_count = 0
finalization_countdown = None


def start_follower_callback(request, response):
    """
    Start the robot.
    In other words, allow it to move (again)
    """
    global should_move
    global right_mark_count
    global finalization_countdown
    should_move = True
    right_mark_count = 0
    finalization_countdown = None
    return response

def stop_follower_callback(request, response):
    """
    Stop the robot
    """
    global should_move
    global finalization_countdown
    should_move = False
    finalization_countdown = None
    return response

def image_callback(msg):
    """
    Function to be called whenever a new Image message arrives.
    Update the global variable 'image_input'
    """
    global image_input
    global blocked
    # If blocked, ignore incoming camera frames and close the preview window
    if blocked:
        try:
            if os.environ.get('DISPLAY') or os.name == 'nt':
                cv2.destroyWindow("output")
        except Exception:
            pass
        return
    image_input = bridge.imgmsg_to_cv2(msg,desired_encoding='bgr8')
    # node.get_logger().info('Received image')

def scan_callback(msg: LaserScan):
    """Update min_front_range using a small frontal arc from LaserScan."""
    global min_front_range
    global blocked
    try:
        if msg.angle_increment == 0.0:
            return
        center = int(round((0.0 - msg.angle_min) / msg.angle_increment))
        half_span = int(max(1, (FRONT_ARC / msg.angle_increment) / 2))
        start = max(0, center - half_span)
        end = min(len(msg.ranges), center + half_span + 1)
        window = [r for r in msg.ranges[start:end]
                  if r and r > 0.0 and not math.isinf(r) and not math.isnan(r)]
        min_front_range = min(window) if window else float('inf')
        
        # Debug output - always show when obstacle is close
        if min_front_range < 1.0:  # Only print when obstacle is close
            print(f"🔍 OBSTACLE SENSOR: min_range={min_front_range:.3f}m, blocked={blocked}, STOP_DISTANCE={STOP_DISTANCE}")
        
        # Show when blocked state changes
        if blocked and min_front_range <= STOP_DISTANCE:
            print(f"🚨 OBSTACLE DETECTED! Distance: {min_front_range:.3f}m - ROBOT STOPPING!")
        elif not blocked and min_front_range > STOP_RELEASE:
            print(f"✅ PATH CLEAR! Distance: {min_front_range:.3f}m - ROBOT RESUMING")
        
        # Publish debug data
        try:
            min_range_pub.publish(Float32(data=min_front_range))
            blocked_pub.publish(Bool(data=blocked))
        except Exception:
            pass
        
        # Hysteresis to prevent rapid stop/start oscillation
        if not blocked:
            blocked = (min_front_range <= STOP_DISTANCE)
        else:
            blocked = (min_front_range < STOP_RELEASE)
    except Exception as e:
        print(f"LaserScan error: {e}")
        min_front_range = float('inf')
        blocked = False

def get_contour_data(mask, out):
    """
    Return the centroid of the largest contour in
    the binary image 'mask' (the line) 
    and return the side in which the smaller contour is (the track mark) 
    (If there are any of these contours),
    and draw all contours on 'out' image
    """ 
    # get a list of contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

    mark = {}
    line = {}

    for contour in contours:
        
        M = cv2.moments(contour)
        # Search more about Image Moments on Wikipedia :)

        if M['m00'] > MIN_AREA:
        # if countor.area > MIN_AREA:

            if (M['m00'] > MIN_AREA_TRACK):
                # Contour is part of the track
                line['x'] = crop_w_start + int(M["m10"]/M["m00"])
                line['y'] = int(M["m01"]/M["m00"])

                # plot the area in light blue
                cv2.drawContours(out, [contour], -1, (255,255,0), 1) 
                cv2.putText(out, str(M['m00']), (int(M["m10"]/M["m00"]), int(M["m01"]/M["m00"])),
                    cv2.FONT_HERSHEY_PLAIN, 2, (255,255,0), 2)
            
            else:
                # Contour is a track mark
                if (not mark) or (mark['y'] > int(M["m01"]/M["m00"])):
                    # if there are more than one mark, consider only 
                    # the one closest to the robot 
                    mark['y'] = int(M["m01"]/M["m00"])
                    mark['x'] = crop_w_start + int(M["m10"]/M["m00"])

                    # plot the area in pink
                    cv2.drawContours(out, [contour], -1, (255,0,255), 1) 
                    cv2.putText(out, str(M['m00']), (int(M["m10"]/M["m00"]), int(M["m01"]/M["m00"])),
                        cv2.FONT_HERSHEY_PLAIN, 2, (255,0,255), 2)


    if mark and line:
    # if both contours exist
        if mark['x'] > line['x']:
            mark_side = "right"
        else:
            mark_side = "left"
    else:
        mark_side = None


    return (line, mark_side)

def timer_callback():
    """
    Function to be called when the timer ticks.
    According to an image 'image_input', determine the speed of the robot
    so it can follow the contour
    """

    global error
    global image_input
    global just_seen_line
    global just_seen_right_mark
    global should_move
    global right_mark_count
    global finalization_countdown
    global blocked

    # HARD STOP: If obstacle detected, immediately stop and return
    if blocked or min_front_range <= STOP_DISTANCE:
        zero = Twist()
        zero.linear.x = 0.0
        zero.linear.y = 0.0
        zero.linear.z = 0.0
        zero.angular.x = 0.0
        zero.angular.y = 0.0
        zero.angular.z = 0.0
        publisher.publish(zero)
        print(f"OBSTACLE DETECTED! Distance: {min_front_range:.3f}m - STOPPING")
        return

    # Wait for the first image to be received
    if type(image_input) != np.ndarray:
        return

    height, width, _ = image_input.shape

    image = image_input.copy()

    global crop_w_start
    crop_h_start, crop_h_stop, crop_w_start, crop_w_stop = crop_size(height, width)

    # get the bottom part of the image (matrix slicing)
    crop = image[crop_h_start:crop_h_stop, crop_w_start:crop_w_stop]
    
    # get a binary picture, where non-zero values represent the line.
    # (filter the color values so only the contour is seen)
    mask = cv2.inRange(crop, lower_bgr_values, upper_bgr_values)

    # get the centroid of the biggest contour in the picture,
    # and plot its detail on the cropped part of the output image
    output = image
    line, mark_side = get_contour_data(mask, output[crop_h_start:crop_h_stop, crop_w_start:crop_w_stop])  
    # also get the side in which the track mark "is"
    
    # Debug output
    if line:
        print(f"Line detected at x={line['x']}, y={line['y']}")
    else:
        print("No line detected")
    
    message = Twist()
    
    if line:
    # if there even is a line in the image:
    # (as the camera could not be reading any lines)      
        x = line['x']

        # error:= The difference between the center of the image
        # and the center of the line (pixels)
        error = x - width//2

        # Use normalized error for scale‑invariant control
        error_norm = float(error) / (width/2)

        # Smooth the error to reduce jitter
        global prev_error_norm
        error_norm_s = ERR_SMOOTH_ALPHA * error_norm + (1.0 - ERR_SMOOTH_ALPHA) * prev_error_norm

        # Adjust forward speed based on tracking error to help cornering
        ae = abs(error_norm_s)
        if ae > 0.65:
            message.linear.x = 0.0
        elif ae > 0.40:
            message.linear.x = 0.08
        elif ae > 0.25:
            message.linear.x = 0.12
        else:
            message.linear.x = LINEAR_SPEED
        just_seen_line = True

        # plot the line centroid on the image
        cv2.circle(output, (int(line['x']), int(crop_h_start + line['y'])), 5, (0,255,0), 7)

    else:
        # There is no line in the image. 
        # Turn on the spot to find it again. 
        if just_seen_line:
            just_seen_line = False
            error = error * LOSS_FACTOR
        message.linear.x = 0.0

    if mark_side != None:
        print("mark_side: {}".format(mark_side))

        if (mark_side == "right") and (finalization_countdown == None) and \
            (abs(error) <= MAX_ERROR) and (not just_seen_right_mark):

            right_mark_count += 1

            if right_mark_count > 1:
                # Start final countdown to stop the robot
                finalization_countdown = int(FINALIZATION_PERIOD / TIMER_PERIOD) + 1
                print("Finalization Process has begun!")

            
            just_seen_right_mark = True
    else:
        just_seen_right_mark = False

    
    # Determine the speed to turn and get the line centered.
    # Compute normalized error even if line was lost (use last error value)
    error_norm = float(error) / (width/2)
    # Smooth and PD term
    d_err = (error_norm - prev_error_norm) / TIMER_PERIOD
    error_norm_s = ERR_SMOOTH_ALPHA * error_norm + (1.0 - ERR_SMOOTH_ALPHA) * prev_error_norm

    # Track persistent high error streak
    global high_err_streak
    if abs(error_norm_s) >= PERSIST_ERR_THRESH:
        high_err_streak = min(PERSIST_COUNT_MAX, high_err_streak + 1)
    else:
        high_err_streak = 0

    # Base PD angular command
    ang_cmd = -(KP_NORM * error_norm_s + KD_NORM * d_err)

    # Asymmetric side boosts
    if error_norm_s < -NEG_BOOST_THRESH:
        ang_cmd *= NEG_ERROR_BOOST
    elif error_norm_s > +POS_BOOST_THRESH:
        ang_cmd *= POS_ERROR_BOOST

    # Extra boost when large error persists
    if high_err_streak >= PERSIST_COUNT_MAX:
        ang_cmd *= PERSIST_BOOST

    # Clamp angular z to a safe maximum
    if ang_cmd > ANG_Z_MAX:
        ang_cmd = ANG_Z_MAX
    elif ang_cmd < -ANG_Z_MAX:
        ang_cmd = -ANG_Z_MAX
    
    message.angular.z = ang_cmd
    prev_error_norm = error_norm_s
    print("Error: {} | Angular Z: {}, ".format(error, message.angular.z))
    



    # Plot the boundaries where the image was cropped (guard ints)
    try:
        cv2.rectangle(output, (int(crop_w_start), int(crop_h_start)), (int(crop_w_stop), int(crop_h_stop)), (0,0,255), 2)
    except Exception:
        pass

    # Uncomment to show the binary picture
    #cv2.imshow("mask", mask)

    # Show the output image to the user (guard for headless)
    try:
        if os.environ.get('DISPLAY') or os.name == 'nt':
            cv2.imshow("output", output)
            cv2.waitKey(5)
    except Exception:
        pass

    # Check for final countdown
    if finalization_countdown != None:
        if finalization_countdown > 0:
            finalization_countdown -= 1

        elif finalization_countdown == 0:
            should_move = False


    # Publish the message to 'cmd_vel'
    if should_move:
        publisher.publish(message)
    else:
        empty_message = Twist()
        publisher.publish(empty_message)


def main():
    rclpy.init()
    global node
    node = Node('follower')

    global publisher
    # Use standard QoS for better compatibility with Gazebo
    publisher = node.create_publisher(Twist, '/cmd_vel', 10)
    subscription = node.create_subscription(Image, 'camera/image_raw',
                                            image_callback,
                                            rclpy.qos.qos_profile_sensor_data)
    # Debug publishers for sensor visibility
    global min_range_pub
    global blocked_pub
    min_range_pub = node.create_publisher(Float32, '/follower/min_range', 10)
    blocked_pub = node.create_publisher(Bool, '/follower/blocked', 10)

    # Narrow LaserScan subscriber (ultrasonic-like) on /gazebo_ros_ultrasonic/out
    scan_sub = node.create_subscription(LaserScan, '/gazebo_ros_ultrasonic/out',
                                        scan_callback,
                                        rclpy.qos.qos_profile_sensor_data)

    timer = node.create_timer(TIMER_PERIOD, timer_callback)

    start_service = node.create_service(Empty, 'start_follower', start_follower_callback)
    stop_service = node.create_service(Empty, 'stop_follower', stop_follower_callback)

    rclpy.spin(node)

try:
    main()
except (KeyboardInterrupt, rclpy.exceptions.ROSInterruptException):
    empty_message = Twist()
    publisher.publish(empty_message)

    node.destroy_node()
    rclpy.shutdown()
    exit()
