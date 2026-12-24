from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'tensegrity'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='faboratory',
    maintainer_email='faboratory@todo.todo',
    description='The tensegrity package',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'image_publisher = src.image_publisher:main',
            'live_render_reconstruction = src.live_render_reconstruction:main',
            'planner = src.planner:main',
            'points_superimposed = src.points_superimposed:main',
            'reconstruction_listener = src.reconstruction_listener:main',
            'RL = src.RL:main',
            'run_tensegrity_Astar = src.run_tensegrity_Astar:main',
            'run_tensegrity_pump = src.run_tensegrity_pump:main',
            'run_tensegrity_RL = src.run_tensegrity_RL:main',
            'run_tensegrity = src.run_tensegrity:main',
            'sensor_calibration = src.sensor_calibration:main',
            'sync_data = src.sync_data:main',
            'voice_calibration_offline = src.voice_calibration_offline:main',
            'voice_calibration = src.voice_calibration:main',
        ],
    },
)
