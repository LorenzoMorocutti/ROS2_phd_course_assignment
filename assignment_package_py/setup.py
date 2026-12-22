from setuptools import find_packages, setup

package_name = 'assignment_package_py'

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
    maintainer='Lorenzo Morocutti',
    maintainer_email='lorenzo.morocutti@libero.it',
    description='Package that allows a user to drive manually a robot safely',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'drive_terminal = assignment_package_py.drive_terminal:main',
            'safe_drive = assignment_package_py.safe_drive:main',
        ],
    },
)
