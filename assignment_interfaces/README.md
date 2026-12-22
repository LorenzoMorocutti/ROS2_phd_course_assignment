# assignment_interfaces Package

Contains a custom ROS 2 message providing information about the closest obstacle to the robot and the current value of the safety threshold and two service definitions shared by assignment_package_py. The first one allows the user to change the safety threshold, while the second one is used to request the avergae of the velocity of the last 5 inputs from the user (or less if 5 inputs still have not been inserted). 

## Interfaces

### Message

`msg/ObstacleInfo.msg`
    ```bash

    float32 distance
    string direction
    float32 threshold


### Services

`srv/SetSafetyThreshold.srv`
    ```bash
    
    float32 threshold
    ---
    bool success
    string message


`srv/GetAverageVelocity.srv`
    ```bash

    ---
    float32 average_linear_velocity
    float32 average_angular_velocity
    uint8 sample_count
