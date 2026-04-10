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

**Challenge:** A tank drive is not as maneuverable as a mechanum drive. In a tank drive it's a lot harder to correct small errors and you are more susceptible to defense. A tank drive also is harder to position for parking or hitting the gate. Additionally knowing where your robot is is helpful for many system. Additionally mechanum drive allows us to use field relative control for driving which is easier on the driver

**Solution:** We used a mechanum drive with PedroPathing. Pedropathing is a library that lets you drive your robot better using PID controllers

**How it Works:** PedroPathing takes the output from the Odometry sensor on the robot and uses fancy algorithms to figure out how to drive somewhere specific on the field which is extremely helpful in Auto.

## Intake

![Intake mechanism showing rollers, chain drive, and diverter](images/intake-annotated.jpg)

**Challenge:** The Starter Bot couldn't intake artifacts. This led to slow cycle times

**Solution:** The RI3D has an intake which helps us have faster cycle times. It also allows us to score better while playing defense.

**How it Works:** Our intake is a two-stage system. The first stage is what initially grabs the artifacts and gets them inside the robot. Then the second stage with boot wheels takes the artifacts to the feeder larger boot wheels. Both stages are powered by a single motor. There is also a beam on a servo called the diverter that sends the balls to either the left or right launcher.

## Dual Shooter

![Inside view of dual flywheel launcher system](images/dual-flywheels-annotated.jpg)

**Challenge:** The starter bot does not have the option to sort the artifacts by color.

**Solution:** The RI3D solves this by having two flywheels to be able to sort the artifacts.

**How it Works:** The previously mentioned diverter can choose which shooter the artifact goes in. Then when we want to shoot the feeder servos for each side power some boot wheels to feed the artifact into the flywheel.

![Launcher state machine diagram](images/launcher-diagram.jpg)

## Color / Distance Sensors

![Close-up of Rev Color Sensor V3 LED illuminating the intake area](images/color-sensor-annotated.jpg)

**Challenge:** We want to know where the artifacts are as its useful for many things. This helps solve lots of other challenges, for example it can help make the launcher more reliable by detecting when an artifact has been fed into the launcher.

**Solution:** We installed 4 Rev Color Sensor V3s on our robot, two in the back and two by the intake so we can detect every possible state. We also realized that if the color sensors are too close to an artifact, they can't tell the color. We 3D printed some mounts to space the color sensors properly.

**How it Works:** The color sensors can also detect distance so we can know if an artifact is there. This is then used in the code to detect when an artifact has been successfully fed. This also gives data to many other systems like the lights and many driver assistance functions.

## Indicator Lights

![Back of robot showing indicator lights, Pinpoint odometry, and mecanum wheels](images/lights-odometry-annotated.jpg)

**Challenge:** The robot is not transparent. It is helpful for the driver to know where and how many artifacts there are on the robot so they know if they should shoot or intake more artifacts.

**Solution:** We have three lights on the back of the robot that show what artifacts are where increasing the driver's situational awareness using the outputs from the color sensors.

**How it Works:** The lights work like this: When there is no artifact it will display the alliance color. When the color sensors detect an artifact then it will show the color of the artifact.

## Limelight

**Challenge:** Having odometry on the robot is great but it drifts and is susceptible to small changes in the starting angle. 

**Solution:** Using a camera to track April Tags is more accurate as the April Tags don't move

**How it Works:** The limelight processes its video feed and outputs data about the robot's position in the code.

## Auto Command System

**Challenge:** It is hard to write autos quickly and easily.

**Solution:** We use a command system which makes programming autos easier

**How it Works:** We have different command types that are based on a base command. Each command type has something to do each loop. There is also a condition for it to be done. We have commands for shooting all the balls, running any function we want, among others. We also have a CommandCommand base class that is a command that runs commands. We use CommandCommand to avoid repeating a lot of code in the command system.

## Driver assistance
We automated many driver tasks during teleop. Automating these task lets the driver focus on shooting and driving instead of minor tasks and reduces cycle time. It also reduces stress on the driver and reduces human error and fouls. The computer is also faster and quicker
- Auto Aim is essential it seems. Using the data from the odometry we can use the atan2 function to find which direction to point the robot in the right direction. We tested out many small changes to where it aims during the season.
- We automatically switch the diverter using the distance sensors.
- To conserve battery and save time we automatically spin up the flywheels when in the launch zones and turn it off when we leave.
- We were having many fouls by intaking more artifacts than we should. We made it so that when we detected three artifacts the intake would automatically turn off. It then turns on when the robot can carry more artifacts.
- Instead of having to pay attention to what launcher the driver shoots from we have a shoot all button that detects where the artifacts and diverter are and then shoots them and switches the diverter when needed.

![ShootAll state machine flowchart](images/shootall-diagram.jpg)

<!-- portfolio-end -->

# Feedback
- Shooter: How it works: Add info about state machine.
- Auto aim - points the robot at the goal.  Explain why it's essential (I think you may have this in the think award but it's OK to repeat here)
- Diverter: Why do we need to switch it?  Because if you intake 2 artifacts on one side with the other side empty, then the diverter can't switch to the other side and you can't intake a third artifact.  So you need to intake one artifact, switch the diverter, and intake two more.  Having the diverter automatically switch sides after it intakes the first artifact makes intake faster and easier.
- Spinning up and down launcher automatically takes advantage of odometry to know where we are on the field.
- Explain the fouls: Running the intake when the robot already has 3 artifacts is likely to get a foul for controlling more than 3 artifacts, or the artifact that you intake will push another one back into the launcher which may launch outside the launch zone, which is also a foul.
- Explain what is needed for reliable shooting: either the intake needs to be running and another ball helps push an artifact into the launch feeders, or the diverter needs to be on the same side as the ball to help push it into the feeders.  So a driver would have to pay attention to which side they were shooting from and which side the diverter was on, and press a lot of buttons to shoot all artifacts.  Now they can just press one and the robot will launch all the artifacts that it carries.
- Add section about Auto Command system
- Consider adding section about I2C read rotation (and also talk about our loop times)