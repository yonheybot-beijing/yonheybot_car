import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class CmdVelAdapter(Node):
    def __init__(self):
        super().__init__('cmd_vel_adapter')

        # 参数
        self.declare_parameter('min_linear_speed', 0.5)
        self.declare_parameter('angular_threshold', 0.05)
        self.declare_parameter('enable_auto_linear', True)

        self.min_linear_speed = self.get_parameter('min_linear_speed').value
        self.angular_threshold = self.get_parameter('angular_threshold').value
        self.enable_auto_linear = self.get_parameter('enable_auto_linear').value

        # 订阅 Foxglove 输入
        self.sub = self.create_subscription(
            Twist,
            '/cmd_vel_in',   # ⭐ 修改：输入话题
            self.callback,
            10
        )

        # 发布到底盘
        self.pub = self.create_publisher(
            Twist,
            '/cmd_vel',   # ⭐ 修改：输出话题
            10
        )

        self.get_logger().info("CmdVel Adapter Started (cmd_vel_in → cmd_vel)")

    def callback(self, msg):
        new_msg = Twist()

        # 拷贝原始数据
        new_msg.linear.x = msg.linear.x
        new_msg.linear.y = msg.linear.y
        new_msg.linear.z = msg.linear.z

        new_msg.angular.x = msg.angular.x
        new_msg.angular.y = msg.angular.y
        new_msg.angular.z = msg.angular.z

        # ⭐ 核心逻辑：纯转向自动补线速度
        if self.enable_auto_linear:
            if abs(msg.angular.z) > self.angular_threshold and abs(msg.linear.x) < self.angular_threshold:
                new_msg.linear.x = self.min_linear_speed

        # ⭐ 防止残留速度（可选优化）
        if abs(msg.angular.z) < 0.01 and abs(msg.linear.x) < 0.01:
            new_msg.linear.x = 0.0

        self.pub.publish(new_msg)


def main(args=None):
    rclpy.init(args=args)
    node = CmdVelAdapter()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()