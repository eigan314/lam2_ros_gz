from setuptools import setup
from glob import glob
import os

package_name = 'follower'

def get_model_files():
    data_files = []
    models_dir = 'models'
    for root, dirs, files in os.walk(models_dir):
        if files:
            install_dir = os.path.join('share', package_name, root)
            file_list = [os.path.join(root, f) for f in files]
            data_files.append((install_dir, file_list))
    return data_files

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name), glob('launch/*.launch.py')),
        (os.path.join('share', package_name), glob('worlds/*.world')),
    ] + get_model_files(),
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Gabriel Nascarella Hishida',
    maintainer_email='gabrielnhn@ufpr.br',
    description='Have a differential drive robot follow a Robotrace track by using a camera.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'follower_node = follower.follower_node:main',
            'tester = follower.test_topic:main'
        ],
    },
)
