import rclpy
from rclpy.node import Node
from std_msgs.msg import Int16

class UltrasonicNode(Node):
    """
    Node responsible for interfacing with ultrasonic sensors and publishing distance data.
    """
    def __init__(self):
        super().__init__('ultrasonic')
        
        # Initialize publisher for ultrasonic distance data
        self.pub_ultrasonic = self.create_publisher(Int16, 'movement/ultrasonic', 10)
        
        self.get_logger().info('Ultrasonic node initialized')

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
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
