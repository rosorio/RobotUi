# Robot UI

In early 2026, Neato/Botvac decided to shut down cloud servers for part of their robot vacuum line, leaving us with unresponsive vacuums that were impossible to program or control via the app.

There are a number of resources on the possibility of controlling Neato vacuum cleaners, so I took advantage of the work done by others to propose another approach to managing my vacuum cleaner that does not require a home automation server.

My approach uses an ESP32 microcontroller board (ESP32-C6-Zero) who embedded a webserver I use to control the vacuum, schedule the tasks and so on.

The work is not finished, but the application is starting to be usable.

My work is specially concentrated on the only Vacuum I have, a Neato D6;

## Wiring

You have a lot of details about how to use wire the serial on [Philip2809/neato-connected](https://github.com/Philip2809/neato-connected) github.
The debug maintenance interface provide a 3.3v power supply which is enough to power the ESP32.
The limitation is you can't use the debug serial and the WIFI at the same time, which triggers the Brown detector causing a reset.

## The application


## Todo


## Screenshots

![image](screenshot_main.png)

![image](screenshot_schedule.png)

## Imported code / modules
 * github:tayfunulu/WiFiManager/wifimgr.py

## Additional ressources
 * [Philip2809/neato-connected](https://github.com/Philip2809/neato-connected) github repo : Howto connect your Neato Vacuum to a Home Assistant as an "ESP device"
 * [jeroenterheerdt/neato-serial](https://github.com/jeroenterheerdt/neato-serial) github repo : Howto use the serial interface to communicate to your Neato robot vacuum cleaners, demo video, serial command manual
 * [RobertSundling/neato-botvac](https://github.com/RobertSundling/neato-botvac) github repo : Neato firmware ressources (latest available firmware, how to flash your Neato vacuum)
 * [Neato Serial Programmer’s Manual 3.1](https://help.neatorobotics.com/wp-content/uploads/2020/07/XV-ProgrammersManual-3_1.pdf)
 * [How to Control a Neato Robot From a Raspberry Pi](https://www.instructables.com/How-to-Control-a-Neato-Robot-From-a-Raspberry-Pi/)
 * [Neato D-Series Lidar and Raspberry Pi 3A+ with ROS](https://hackaday.io/project/171893-neato-d-series-lidar-and-raspberry-pi-3a-with-ros)
 * [neato-connected-D8](https://github.com/algaen/neato-connected-D8) more details about the D8, and picture of D3 to D8 boards descriptions
 * [LoyVanBeek/neato_ros2](https://github.com/LoyVanBeek/neato_ros2)
 * [Neato ROS drivers, catkinized, and ready for ROS Groovy and newer](https://github.com/mikeferguson/neato_robot)
 * [ROS 2 Documentation](https://wiki.ros.org/2dnav_neato)
 * [ROS2 Using Neato BotVac D5 Connected Robot & 8GB Raspberry Pi4](https://www.technologyx2.com/blog_hightech/2021/6/6/project-ros2-using-neato-botvac-d5-connected-robot-amp-raspberry-pi4-8bg)
 * [Neato + ROS = Robot Navigation](https://www.servomagazine.com/magazine/article/neato-ros-robot-navigation)
 * [Neato Scheduler](https://github.com/HawtDogFlvrWtr/botvac-wifi)

