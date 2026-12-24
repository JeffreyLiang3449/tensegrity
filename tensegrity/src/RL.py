#!/usr/bin/env python3
import os
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.task import Future
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Point
from tensegrity.msg import State, Action
from tensegrity_perception.srv import GetPose
from scipy.spatial.transform import Rotation as R
from Tensegrity_model_inputs import *
from policy import ctrl_policy


class MotionPlanner(Node):

	def __init__(self,fps=7,path_to_model="actor_4000000.pth"):
		super.__init__('motion_planner')
		sub_topic = '/state_msg'
		pub_topic = '/action_msg'
		self.sub = self.create_subscription(State,sub_topic,self.callback,10)
		self.pub = self.create_publisher(Action,pub_topic,10)
		self.get_pose_request = self.create_client(GetPose, 'get_pose')

		# define the control policy from the RL model
		self.CTRL = ctrl_policy(fps,path_to_model)
		self.count = 0

	def callback(self,msg):
		# receiving a state message means the robot is ready for the next action
		print('Action ' + str(self.count))

		# get pose
		# COM,axis,self.endcaps = self.get_pose()
		pose_future = self.get_pose()

		def get_pose_callback(future):
			try:
				COM,axis,self.endcaps = future.result()
				# get next action
				action = self.CTRL.get_action(self.endcaps)

				# publish results
				action_msg = Action()
				self.pub.publish(action_msg)
				self.count += 1
			except Exception as e:
				self.get_logger().error(f'Failed to get pose {e}')

		pose_future.add_done_callback(get_pose_callback)

	def get_pose(self):
		service_name = "get_pose"
		
		vectors = np.array([[0.0,0.0,0.0]])
		centers = []
		endcaps = []

		request = GetPose.Request()
		service_future = self.get_pose_request.call_async(request)
		self.get_logger().info("Request sent. Waiting for response...")
		pose_future = Future()

		def calc_pose(future):
			self.get_logger().info(f"Got response. Request success: {response.success}")
			try:
				response = future.result()
				if response.success:
					for pose in response.poses:
						
						rotation_matrix = R.from_quat([pose.orientation.x, pose.orientation.y, pose.orientation.z,pose.orientation.w]).as_matrix()
						
						unit_vector = rotation_matrix[:,2]
						center = [pose.position.x,pose.position.y,pose.position.z]
						endcaps.append(np.array(center) + L/2*unit_vector)
						endcaps.append(np.array(center) - L/2*unit_vector)
						
						centers.append(center)
						vectors += unit_vector
				COM = np.mean(np.array(centers),axis=0)
				principal_axis = vectors/np.linalg.norm(vectors)
				endcaps = np.array(endcaps)/100 # convert to meters
				# reformat COM and PA
				COM = np.reshape(COM[0:2],(2,1))
				principal_axis = principal_axis[:,0:2]
				principal_axis = np.reshape(principal_axis,(2,1))
				pose_future.set_result((COM, principal_axis, endcaps))
			except Exception as e:
				pose_future.set_exception(e)

		service_future.add_done_callback(calc_pose)
		return pose_future

if __name__ == '__main__':
	rclpy.init()
	planner = MotionPlanner()
	rclpy.spin(planner)
	planner.destroy_node()
	rclpy.shutdown()