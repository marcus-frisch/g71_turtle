import rclpy
from rclpy.node import Node
from std_msgs.msg import Int16
import RPi.GPIO as GPIO
import time

class UltrasonicNode(Node):
    """
    Node responsible for interfacing with two HC-SR04 ultrasonic sensors 
    and publishing the closest distance data for Artheus.
    """
    def __init__(self):
        super().__init__('ultrasonic')
        
        # Initialize publisher for ultrasonic distance data
        self.pub_ultrasonic = self.create_publisher(Int16, '/ultrasonic', 10)
        
        # Define GPIO pins for Sensor 1 (Left)
        self.TRIG1 = 23  # Physical Pin 16
        self.ECHO1 = 24  # Physical Pin 18
        
        # Define GPIO pins for Sensor 2 (Right)
        self.TRIG2 = 27  # Physical Pin 13
        self.ECHO2 = 22  # Physical Pin 15
        
        # Set up GPIO using BCM numbering
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        
        GPIO.setup(self.TRIG1, GPIO.OUT)
        GPIO.setup(self.ECHO1, GPIO.IN)
        
        GPIO.setup(self.TRIG2, GPIO.OUT)
        GPIO.setup(self.ECHO2, GPIO.IN)
        
        # Settle the triggers
        GPIO.output(self.TRIG1, False)
        GPIO.output(self.TRIG2, False)
        
        # Create a timer to read and publish data periodically (e.g., 10 Hz)
        self.timer_period = 0.1  # seconds
        self.timer = self.create_timer(self.timer_period, self.timer_callback)
        
        self.get_logger().info('Artheus ultrasonic node initialized and reading sensors')

    def get_distance(self, trig_pin, echo_pin):
        # Send a 10us pulse to trigger pin
        GPIO.output(trig_pin, True)
        time.sleep(0.00001)
        GPIO.output(trig_pin, False)
        
        start_time = time.time()
        stop_time = time.time()
        
        # Set a timeout so the node doesn't freeze if a sensor disconnects
        # 0.04s timeout is roughly equivalent to a distance of ~6.8 meters
        timeout = start_time + 0.04
        
        # Wait for echo to go HIGH
        while GPIO.input(echo_pin) == 0:
            start_time = time.time()
            if start_time > timeout:
                return 400.0  # Return a max out-of-range value
                
        # Wait for echo to go LOW
        while GPIO.input(echo_pin) == 1:
            stop_time = time.time()
            if stop_time > timeout:
                return 400.0  # Return a max out-of-range value
                
        # Calculate time elapsed
        time_elapsed = stop_time - start_time
        
        # Speed of sound is 34300 cm/s
        # Distance = (Time elapsed * Speed of sound) / 2
        distance = (time_elapsed * 34300) / 2
        
        return distance

    def timer_callback(self):
        # Read from both sensors
        dist1 = self.get_distance(self.TRIG1, self.ECHO1)
        time.sleep(0.01)  # Brief pause between reads to avoid cross-interference
        dist2 = self.get_distance(self.TRIG2, self.ECHO2)
        
        # Determine the closest reading
        closest_dist = min(dist1, dist2)
        
        # Publish the closest reading
        msg = Int16()
        msg.data = int(closest_dist)  # Convert to Int16 compatible integer
        self.pub_ultrasonic.publish(msg)
        
        # Log the distances for debugging
        self.get_logger().info(f'S1: {dist1:.1f}cm, S2: {dist2:.1f}cm | Closest: {msg.data}cm')

def main(args=None):
    # Initialize the ROS2 communication
    rclpy.init(args=args)
    # Instantiate the node
    node = UltrasonicNode()
    try:
        # Keep the node running until interrupted
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Clean up resources before shutting down
        node.destroy_node()
        GPIO.cleanup()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()