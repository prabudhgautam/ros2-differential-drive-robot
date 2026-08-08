import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node
import xacro

def generate_launch_description():

    #robot name in xacro file
    robotXacro_Name='fresh_bot'

    # this is the name of our package, at the same time this the name of the
    # folder that will be used to define the paths
    name_of_package = 'my_robot_description'

    # this is a relative path to the xacro file defining the model
    modelFileRelativePath='model/bot_v2.xacro'

    #this is the absolute path to the model
    pathModelFile= os.path.join(get_package_share_directory(name_of_package), modelFileRelativePath)

    #get the robor description from xacro model file
    robot_Description = xacro.process_file(pathModelFile).toxml()

    #this is launch file from gazebo_ros package, it will launch gazebo and spawn the robot
    gazebo_rospackagelaunch = PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'))
    #this is launch description
    #this is if you are using your empty world model
    gazeboLaunch = IncludeLaunchDescription(gazebo_rospackagelaunch,launch_arguments={'gz_args': ['-r -v -v4 empty.sdf'],'on_exit_shutdown': 'true'}.items())

    #gazebo node
    SpawnModelNodeGazebo = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-name', robotXacro_Name,
        '-topic', 'robot_description'],
        output='screen')

    #robot state publisher node
    RobotStatePublisherNode = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_Description,
        'use_sim_time': True}]
        )

    #used to control robot from ros2
    bridge_params = os.path.join(get_package_share_directory(name_of_package),'parameters','parameters_bridge.yaml')

    start_gazebo_ros_bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['--ros-args','-p',
        f'config_file:={bridge_params}',],
        output='screen')

    #here we create an empty launch description object
    launchDescriptionObject = LaunchDescription()

    #add gazebolaunch
    launchDescriptionObject.add_action(gazeboLaunch)

    #add spawn model node
    launchDescriptionObject.add_action(SpawnModelNodeGazebo)
    #add robot state publisher node
    launchDescriptionObject.add_action(RobotStatePublisherNode)
    #add bridge node
    launchDescriptionObject.add_action(start_gazebo_ros_bridge_cmd)

    return launchDescriptionObject