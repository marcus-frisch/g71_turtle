import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage
import cv2


class CameraNode(Node):

    def __init__(self):
        super().__init__('camera')

        # Publishers
        self.pub_rgb1 = self.create_publisher(
            CompressedImage,
            'camera/rgb1/compImg',
            10
        )

        # self.pub_rgb2 = self.create_publisher(
        #     CompressedImage,
        #     'camera/rgb2/compImg',
        #     10
        # )

        # Open two cameras
        self.cap1 = cv2.VideoCapture(2)
        # self.cap2 = cv2.VideoCapture(3)

        if not self.cap1.isOpened():
            self.get_logger().error("Could not open camera 0")

        # if not self.cap2.isOpened():
        #     self.get_logger().error("Could not open camera 1")

        # Alternate state
        # self.use_cam1 = True

        # Timer every 5 seconds
        self.timer = self.create_timer(2.0, self.timer_callback)

        self.get_logger().info("Single camera node running (every 5s)")

    def timer_callback(self):

        # Select camera
        # cap = self.cap1 if self.use_cam1 else self.cap2
        # pub = self.pub_rgb1 if self.use_cam1 else self.pub_rgb2
        # cam_id = 1 if self.use_cam1 else 2
        cap = self.cap1
        pub = self.pub_rgb1
        cam_id = 1

        # Purge the OpenCV buffer by grabbing and discarding stale frames.
        # This ensures we process the freshest image instead of one taken seconds ago.
        for _ in range(5):
            cap.grab()

        ret, frame = cap.read()

        if not ret:
            self.get_logger().warn(f"Camera {cam_id} failed to capture frame")
            # self.use_cam1 = not self.use_cam1
            return

        # Encode
        success, buffer = cv2.imencode('.jpg', frame)

        if not success:
            self.get_logger().warn(f"JPEG encoding failed for camera {cam_id}")
            # self.use_cam1 = not self.use_cam1
            return

        msg = CompressedImage()
        msg.format = "jpeg"
        msg.data = buffer.tobytes()

        pub.publish(msg)

        self.get_logger().info(f"Published from camera {cam_id}")

        # Toggle camera for next cycle
        # self.use_cam1 = not self.use_cam1

    def destroy_node(self):
        self.cap1.release()
        # self.cap2.release()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = CameraNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
