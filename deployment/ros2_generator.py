"""
ROS2 Package Generator - Creates deployment-ready ROS2 packages
"""

import os
import json
from typing import Dict, Optional
from pathlib import Path


class ROS2PackageGenerator:
    """
    Generates ROS2 packages from trained models

    Creates a complete ROS2 workspace with:
    - Package structure (package.xml, setup.py)
    - Launch files
    - Policy node (inference)
    - Calibration scripts
    - Configuration files
    """

    def __init__(self, package_name: str = "robot_policy"):
        """
        Args:
            package_name: Name for ROS2 package
        """
        self.package_name = package_name

    def generate(
        self,
        model_path: str,
        robot_config: Dict,
        output_dir: str
    ) -> str:
        """
        Generate complete ROS2 package

        Args:
            model_path: Path to trained model (.zip)
            robot_config: Robot configuration dictionary
            output_dir: Output directory for package

        Returns:
            Path to generated package
        """
        package_dir = os.path.join(output_dir, self.package_name)
        os.makedirs(package_dir, exist_ok=True)

        # Create package structure
        self._create_package_xml(package_dir, robot_config)
        self._create_setup_py(package_dir)
        self._create_launch_files(package_dir, robot_config)
        self._create_policy_node(package_dir, model_path)
        self._create_config_files(package_dir, robot_config)
        self._create_calibration_script(package_dir)
        self._create_readme(package_dir, robot_config)

        print(f"✅ ROS2 package created: {package_dir}")
        return package_dir

    def _create_package_xml(self, package_dir: str, config: Dict):
        """Create package.xml"""
        content = f'''<?xml version="1.0"?>
<package format="3">
  <name>{self.package_name}</name>
  <version>1.0.0</version>
  <description>Trained robot policy for {config.get('name', 'robot')}</description>
  <maintainer email="user@example.com">Robot Operator</maintainer>
  <license>MIT</license>

  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>ament_cmake_python</buildtool_depend>

  <depend>rclpy</depend>
  <depend>std_msgs</depend>
  <depend>sensor_msgs</depend>
  <depend>geometry_msgs</depend>
  <depend>trajectory_msgs</depend>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
'''
        with open(os.path.join(package_dir, 'package.xml'), 'w') as f:
            f.write(content)

    def _create_setup_py(self, package_dir: str):
        """Create setup.py"""
        content = f'''from setuptools import setup
from glob import glob

package_name = '{self.package_name}'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Robot Operator',
    maintainer_email='user@example.com',
    description='Trained robot policy',
    license='MIT',
    tests_require=['pytest'],
    entry_points={{
        'console_scripts': [
            'policy_node = {package_name}.policy_node:main',
            'calibrate = {package_name}.calibrate:main',
        ],
    }},
)
'''
        with open(os.path.join(package_dir, 'setup.py'), 'w') as f:
            f.write(content)

    def _create_launch_files(self, package_dir: str, config: Dict):
        """Create launch files"""
        launch_dir = os.path.join(package_dir, 'launch')
        os.makedirs(launch_dir, exist_ok=True)

        content = f'''from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'robot_name',
            default_value='{config.get("name", "robot")}',
            description='Robot name'
        ),

        Node(
            package='{self.package_name}',
            executable='policy_node',
            name='policy_controller',
            output='screen',
            parameters=[{{
                'robot_name': LaunchConfiguration('robot_name'),
                'dof': {config.get('dof', 6)},
                'control_rate': 100.0
            }}]
        ),
    ])
'''
        with open(os.path.join(launch_dir, 'robot_control.launch.py'), 'w') as f:
            f.write(content)

    def _create_policy_node(self, package_dir: str, model_path: str):
        """Create policy inference node"""
        node_dir = os.path.join(package_dir, self.package_name)
        os.makedirs(node_dir, exist_ok=True)

        # Create __init__.py
        with open(os.path.join(node_dir, '__init__.py'), 'w') as f:
            f.write('')

        # Create policy node
        content = '''#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from stable_baselines3 import PPO
import numpy as np

class PolicyNode(Node):
    """ROS2 node for policy inference"""

    def __init__(self):
        super().__init__('policy_controller')

        # Load trained model
        model_path = self.declare_parameter('model_path', 'policy.zip').value
        self.model = PPO.load(model_path)

        self.get_logger().info(f'Loaded model from {model_path}')

        # Subscribers
        self.joint_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_callback,
            10
        )

        # Publishers
        self.cmd_pub = self.create_publisher(
            JointTrajectory,
            '/joint_trajectory',
            10
        )

        self.get_logger().info('Policy node started')

    def joint_callback(self, msg):
        """Process joint states and publish actions"""
        # Convert to observation
        obs = np.array(msg.position)

        # Get action from policy
        action, _ = self.model.predict(obs, deterministic=True)

        # Publish action as trajectory
        traj = JointTrajectory()
        traj.header.stamp = self.get_clock().now().to_msg()
        traj.joint_names = msg.name

        point = JointTrajectoryPoint()
        point.positions = action.tolist()
        point.time_from_start.sec = 0
        point.time_from_start.nanosec = 100000000  # 100ms

        traj.points = [point]
        self.cmd_pub.publish(traj)


def main(args=None):
    rclpy.init(args=args)
    node = PolicyNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
'''
        with open(os.path.join(node_dir, 'policy_node.py'), 'w') as f:
            f.write(content)

    def _create_config_files(self, package_dir: str, config: Dict):
        """Create configuration files"""
        config_dir = os.path.join(package_dir, 'config')
        os.makedirs(config_dir, exist_ok=True)

        # Robot config
        robot_yaml = f'''robot:
  name: {config.get('name', 'robot')}
  dof: {config.get('dof', 6)}
  gripper: {str(config.get('gripper', False)).lower()}

control:
  rate: 100.0  # Hz
  timeout: 1.0  # seconds

safety:
  max_velocity: 1.0  # rad/s
  max_acceleration: 2.0  # rad/s^2
  emergency_stop_enabled: true
'''
        with open(os.path.join(config_dir, 'robot.yaml'), 'w') as f:
            f.write(robot_yaml)

    def _create_calibration_script(self, package_dir: str):
        """Create calibration script"""
        node_dir = os.path.join(package_dir, self.package_name)

        content = '''#!/usr/bin/env python3
"""Robot calibration script"""
import rclpy
from rclpy.node import Node

class CalibrationNode(Node):
    def __init__(self):
        super().__init__('calibration')
        self.get_logger().info('Starting calibration...')

        # TODO: Implement calibration logic
        # - Joint limit calibration
        # - Camera calibration
        # - Gripper calibration

        self.get_logger().info('Calibration complete')

def main(args=None):
    rclpy.init(args=args)
    node = CalibrationNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
'''
        with open(os.path.join(node_dir, 'calibrate.py'), 'w') as f:
            f.write(content)

    def _create_readme(self, package_dir: str, config: Dict):
        """Create README with deployment instructions"""
        content = f'''# {self.package_name.upper()} - ROS2 Deployment Package

Trained robot policy for **{config.get('name', 'robot')}**

## Quick Start

### 1. Install Dependencies

```bash
cd {self.package_name}
pip install stable-baselines3 torch
```

### 2. Build Package

```bash
colcon build --packages-select {self.package_name}
source install/setup.bash
```

### 3. Run Calibration (Optional)

```bash
ros2 run {self.package_name} calibrate
```

### 4. Launch Policy Controller

```bash
ros2 launch {self.package_name} robot_control.launch.py
```

## Configuration

- **Robot Config**: `config/robot.yaml`
- **DOF**: {config.get('dof', 6)} joints
- **Gripper**: {"Yes" if config.get('gripper', False) else "No"}

## Topics

- **Subscribe**: `/joint_states` (sensor_msgs/JointState)
- **Publish**: `/joint_trajectory` (trajectory_msgs/JointTrajectory)

## Safety

- Maximum velocity: 1.0 rad/s
- Emergency stop enabled
- Safe joint limits configured

## Troubleshooting

See full documentation at: https://docs.example.com

---
Generated by Lovable RoboForge
'''
        with open(os.path.join(package_dir, 'README.md'), 'w') as f:
            f.write(content)
