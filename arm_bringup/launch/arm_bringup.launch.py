import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    # 查找包路径
    pkg_robot_description = FindPackageShare('alicia_d_descriptions')
    pkg_robot_bringup = FindPackageShare('arm_bringup')
    pkg_moveit_config = FindPackageShare('arm_moveit_config')

    # URDF 路径
    urdf_path = PathJoinSubstitution([
        pkg_robot_description,
        'urdf',
        "Alicia_D_v5_6",
        'Alicia_D_v5_6_gripper_50mm.urdf.xacro'
    ])

    # RViz 配置路径
    rviz_config_path = PathJoinSubstitution([
        pkg_moveit_config,
        'config',
        'moveit.rviz'
    ])

    # 控制器管理器配置文件路径
    controller_manager_config = PathJoinSubstitution([
        pkg_robot_bringup,
        'config',
        'controller_manager.yaml'
    ])

    # 获取机器人描述（通过 xacro 处理）
    robot_description_content  = Command([
        'xacro ', urdf_path
    ])

    robot_description = ParameterValue(
        robot_description_content,
        value_type=str  # 明确指定为字符串类型
    )

    # Robot State Publisher 节点
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description
        }],
        output='screen'
    )

    # Controller Manager 节点
    controller_manager_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[
            {'robot_description': robot_description},
            controller_manager_config
        ],
        output='screen'
    )

    # Joint State Broadcaster Spawner
    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen'
    )

    # Arm Controller Spawner
    arm_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['arm_controller'],
        output='screen'
    )

    # Gripper Controller Spawner
    gripper_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['gripper_controller'],
        output='screen'
    )

    # MoveIt2 Move Group
    move_group_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                pkg_moveit_config,
                'launch',
                'move_group.launch.py'
            ])
        ])
    )

    # RViz2 节点
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config_path],
        output='screen'
    )

    # 创建 LaunchDescription
    ld = LaunchDescription()

    # 添加所有动作
    ld.add_action(robot_state_publisher_node)
    ld.add_action(controller_manager_node)
    ld.add_action(joint_state_broadcaster_spawner)
    ld.add_action(arm_controller_spawner)
    ld.add_action(gripper_controller_spawner)
    ld.add_action(move_group_launch)
    ld.add_action(rviz2_node)

    return ld