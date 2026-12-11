from setuptools import find_packages, setup

package_name = "odom_watchdog"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=("test",)),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Techyshashi",
    maintainer_email="user@example.com",
    description="ROS 2 odometry dropout watchdog",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "watchdog_node = odom_watchdog.watchdog_node:main",
            "synthetic_odom_publisher = odom_watchdog.synthetic_odom_publisher:main",
            "watchdog_gui = odom_watchdog.watchdog_gui:main",
        ],
    },
)
