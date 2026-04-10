### Control Award (Section 6.3.7)

The Control Award celebrates a team that uses sensors and software to increase the ROBOT’S functionality during gameplay. This award is given to the team that demonstrates innovative thinking and solutions to solve game challenges such as autonomous operation, improving mechanical systems with intelligent control, or using sensors to achieve better results. The solution(s) should work consistently during MATCHES but does not have to work all the time. Solutions considered for this award are not solely limited to the AUTO period of the MATCH and may also be used during TELEOP. The team’s PORTFOLIO must contain a summary of the software, sensors, and mechanical control but would not include copies of the code itself.

- The portfolio MUST include:
  - [ ] Hardware and/or software control components on the robot
  - [ ] Which challenges each component/system is intended to solve
  - [ ] How each component/system works
- Team must use one or more hardware or software solutions to improve ROBOT functionality by using external feedback and control.

Encouraged:
- [ ] The control solution(s) should work consistently during most MATCHES.
- [ ] Team could discuss, describe, display, or document how the solution may consider reliability either through demonstrated effectiveness or identification of how the solution could be improved
- [ ] Use of the engineering process to develop the control solutions (sensors, hardware and/or algorithms) used on the ROBOT includes lessons learned.

<!-- portfolio-start -->
# Control Award

We have many control systems on our robot with many of them are interlinked and can be split in many different ways.

![Top-down view showing launcher and Limelight 3A camera](images/launcher-topdown-annotated.jpg)

## Mechanum drive / PedroPathing / Odometry

![Underside view showing drivetrain motors, odometry pods, and diverter](images/underside-annotated.jpg)

## Intake

![Intake mechanism showing rollers, chain drive, and diverter](images/intake-annotated.jpg)

## Shooter

![Inside view of dual flywheel launcher system](images/dual-flywheels-annotated.jpg)

## Color / Distance Sensors

![Close-up of Rev Color Sensor V3 LED illuminating the intake area](images/color-sensor-annotated.jpg)

We had a problem with sometimes the feeders wouldn't get a ball shot or would shoot two balls. We added 4 Rev Color Sensor V3's to our robot. two on the back and two on the front. Then in the code we had it so that when it detected the ball was shot it would stop the feeders. They also tell us the color of the balls for the indicator lights, however we had an issue where if the sensor was too close to a ball it couldn't detect color. to fix this we 3D printed a mount to hold the ball further away.

## Indicator Lights

![Back of robot showing indicator lights, Pinpoint odometry, and mecanum wheels](images/lights-odometry-annotated.jpg)

**Challenge:** The robot is not transparent. It is helpful for the driver to know where and how many balls there are on the robot. 

**Solution:** We have three lights on the back of the robot that show what balls are where increasing the driver's situational awareness using the outputs from the color sensors.

**How it Works:** The lights work like this: When there is no ball it will display the alliance color. When the color sensors detect a ball then it will show the color of the ball.

## Driver assistance
We automated many driver tasks during teleop. Automating these task lets the driver focus on shooting and driving instead of minor tasks and reduces cycle time. It also reduces stress on the driver and reduces human error and fouls. The computer is also faster and quicker
- Auto Aim is essential it seems. Using the data from the odometry we can use the atan2 function to find which direction to point the robot in the right direction. We tested out many small changes to where it aims during the season.
- We automatically switch the diverter using the distance sensors.
- To conserve battery and save time we automatically spin up the flywheels when in the launch zones and turn it off when we leave.
- We were having many fouls by intaking more balls than we should. We made it so that when we detected three balls the intake would automatically turn off. It then turns on when the robot can carry more balls.
- Instead of having to pay attention to what launcher the driver shoots from we have a shoot all button that detects where the balls and diverter are and then shoots them and switches the diverter when needed.
 