# SensorMind Phase 4 — Rule catalogue

70 active draft production rules. R065–R070 remain deferred. Source IDs refer to `Backend/knowledge_base/sources.json`. Certainty factors are null (unelicited); all configurations are candidates only.

## Requirements

### R001 — priority 85, effective salience 52

- IF navigation_type = exploration
- THEN requirement = mapping; requirement = localization
- Explanation: This project models autonomous exploration as needing map building and localization.
- Source IDs: POLICY01

### R002 — priority 85, effective salience 51

- IF navigation_type = predefined_map
- THEN requirement = localization
- Explanation: Map-based navigation needs a pose relative to the existing map.
- Source IDs: POLICY01

### R003 — priority 85, effective salience 50

- IF (localization = required OR requirement = localization)
- THEN requirement = odometry
- Explanation: Localization needs pose estimation; motion measurements are useful supporting information.
- Source IDs: SRC01, SRC02

### R004 — priority 85, effective salience 49

- IF (robot_type = line_follower OR line_following = required)
- THEN requirement = line_detection
- Explanation: Marked-line tracking requires a way to detect the line.
- Source IDs: SRC03

### R005 — priority 85, effective salience 48

- IF colour_recognition = required
- THEN requirement = colour_vision
- Explanation: Colour recognition requires colour-sensitive observations.
- Source IDs: SRC01

### R006 — priority 85, effective salience 47

- IF mapping = 3d
- THEN requirement = mapping; requirement = spatial_depth
- Explanation: A 3D mapping objective requires spatial geometry information.
- Source IDs: SRC01

### R007 — priority 85, effective salience 46

- IF human_interaction = frequent
- THEN verification_needed = human_obstacle_risk
- Explanation: Shared workspaces need a separate obstacle-risk assessment; this is not a safety certification.
- Source IDs: POLICY01

### R008 — priority 85, effective salience 45

- IF (reliability = high OR redundancy = required)
- THEN requirement = robustness_review
- Explanation: High reliability or redundancy motivates complementary sensing and failure-mode review.
- Source IDs: POLICY01

## Environment

### R009 — priority 90, effective salience 62

- IF (lighting = low OR lighting = variable)
- THEN risk = passive_vision
- Explanation: Passive vision may degrade in poor or changing illumination.
- Source IDs: SRC01

### R010 — priority 90, effective salience 61

- IF transparent_obstacles = present
- THEN risk = optical_detection
- Explanation: Transparent targets can cause unreliable optical returns in some sensors.
- Source IDs: SRC01

### R011 — priority 90, effective salience 60

- IF reflective_surfaces = present
- THEN risk = optical_detection
- Explanation: Reflective targets may cause model-dependent optical ranging errors.
- Source IDs: SRC01

### R012 — priority 90, effective salience 59

- IF floor_condition = slippery
- THEN risk = wheel_slip
- Explanation: Wheel slip can invalidate assumptions in wheel odometry.
- Source IDs: SRC01, SRC02

### R013 — priority 90, effective salience 58

- IF floor_condition = uneven
- THEN verification_needed = motion_and_mounting
- Explanation: Review mechanical mounting and motion estimation on uneven floors.
- Source IDs: POLICY01

### R014 — priority 90, effective salience 57

- IF dust = high
- THEN verification_needed = optical_contamination
- Explanation: Inspect optical window contamination and suitable enclosure specifications.
- Source IDs: SRC01, POLICY01

### R015 — priority 90, effective salience 56

- IF overhanging_obstacles = present
- THEN requirement = vertical_coverage
- Explanation: Obstacles at different heights motivate vertical sensing coverage checks.
- Source IDs: SRC01

### R016 — priority 90, effective salience 55

- IF area_size = large
- THEN verification_needed = sensor_range
- Explanation: Check actual sensing range and coverage for the operating area.
- Source IDs: POLICY01

### R017 — priority 90, effective salience 54

- IF operating_speed = high
- THEN verification_needed = latency_and_stopping_distance
- Explanation: High speed requires separate sensing latency and stopping-distance checks.
- Source IDs: POLICY01

### R018 — priority 90, effective salience 53

- IF line_contrast = low
- THEN risk = line_detection
- Explanation: Low measured contrast can make reflectance line discrimination difficult.
- Source IDs: SRC03

## Suitability

### R019 — priority 70, effective salience 28

- IF (mapping = 2d AND supports_geometric_scan = lidar_2d)
- THEN candidate_sensor = lidar_2d; requirement = mapping
- Explanation: 2D scanning LiDAR is a candidate source of planar geometry.
- Source IDs: SRC01

### R020 — priority 70, effective salience 27

- IF (requirement = spatial_depth AND supports_spatial_depth = depth_camera)
- THEN candidate_sensor = depth_camera
- Explanation: Depth sensing is a candidate for spatial geometry; verify actual field of view.
- Source IDs: SRC01

### R021 — priority 70, effective salience 26

- IF (requirement = colour_vision AND supports_colour_image = rgb_camera)
- THEN candidate_sensor = rgb_camera
- Explanation: RGB imaging provides colour observations for a compatible recognition algorithm.
- Source IDs: SRC01

### R022 — priority 70, effective salience 25

- IF (object_recognition = required AND supports_colour_image = rgb_camera)
- THEN candidate_sensor = rgb_camera; verification_needed = recognition_algorithm
- Explanation: Consider RGB imagery; recognition also requires a suitable algorithm and validation.
- Source IDs: SRC01

### R023 — priority 70, effective salience 31

- IF (requirement = line_detection AND line_contrast = high AND supports_line_contrast = ir_reflectance)
- THEN candidate_sensor = ir_reflectance; candidate_configuration = line_basic
- Explanation: Adequate measured contrast supports a reflectance-array candidate for marked paths.
- Source IDs: SRC03

### R024 — priority 70, effective salience 24

- IF (requirement = odometry AND supports_wheel_odometry = wheel_encoder)
- THEN candidate_sensor = wheel_encoder
- Explanation: Wheel rotation can support odometry on a wheeled robot.
- Source IDs: SRC02

### R025 — priority 70, effective salience 23

- IF (obstacle_detection = required AND supports_local_proximity = ultrasonic)
- THEN candidate_sensor = ultrasonic; verification_needed = proximity_coverage
- Explanation: Fixed ultrasonic sensors are candidates for local proximity, not automatic full coverage.
- Source IDs: SRC01

### R026 — priority 70, effective salience 22

- IF (requirement = odometry AND supports_angular_motion = imu)
- THEN candidate_sensor = imu
- Explanation: Inertial measurements complement wheel odometry.
- Source IDs: SRC02

### R027 — priority 70, effective salience 33

- IF (obstacle_detection = required AND mounting_space = limited AND detection_coverage = front AND supports_local_proximity = optical_tof)
- THEN candidate_sensor = optical_tof; candidate_configuration = compact_proximity
- Explanation: Compact optical ToF is a local proximity candidate if space is limited; check range and field of view.
- Source IDs: SRC04

### R028 — priority 70, effective salience 30

- IF (requirement = odometry AND (lighting = bright OR lighting = normal) AND supports_visual_features = rgb_camera)
- THEN candidate_sensor = rgb_camera; visual_localization_candidate = yes; verification_needed = visual_features_and_compute
- Explanation: Adequate lighting makes visual localization worth investigating, not automatically feasible.
- Source IDs: SRC01

### R029 — priority 70, effective salience 32

- IF (operating_speed = low AND budget = low AND obstacle_detection = required AND candidate_sensor = ultrasonic)
- THEN candidate_configuration = basic_proximity
- Explanation: Consider simple local proximity sensing for a low-speed, resource-constrained robot; verify real cost and coverage.
- Source IDs: SRC01, POLICY01

### R030 — priority 70, effective salience 29

- IF ((mapping = 2d OR navigation_type = predefined_map) AND risk = passive_vision AND supports_geometric_scan = lidar_2d)
- THEN candidate_sensor = lidar_2d; lidar_low_light_candidate = yes; verification_needed = geometric_features
- Explanation: Geometric LiDAR deserves investigation when passive vision is at risk; geometry and model performance still matter.
- Source IDs: SRC01

## Limitations

### R031 — priority 80, effective salience 41

- IF ((candidate_sensor = lidar_2d OR existing_sensor = lidar_2d) AND risk = optical_detection)
- THEN warning = lidar_optical_returns; verification_needed = optical_target_detection
- Explanation: A scanning LiDAR may miss or mismeasure some transparent or reflective targets.
- Source IDs: SRC01

### R032 — priority 80, effective salience 40

- IF ((candidate_sensor = rgb_camera OR existing_sensor = rgb_camera) AND risk = passive_vision)
- THEN warning = passive_rgb_low_light
- Explanation: Low or variable lighting can degrade passive RGB perception.
- Source IDs: SRC01

### R033 — priority 80, effective salience 44

- IF (existing_only = wheel_encoder AND requirement = odometry AND risk = wheel_slip)
- THEN warning = encoder_only_slip
- Explanation: An encoder-only installed configuration can accumulate localization errors when wheels slip.
- Source IDs: SRC01, SRC02

### R034 — priority 80, effective salience 39

- IF (existing_only = imu AND requirement = odometry)
- THEN warning = imu_only_drift
- Explanation: An IMU alone does not establish accurate long-term position because integration errors accumulate.
- Source IDs: SRC01, SRC02

### R035 — priority 80, effective salience 43

- IF (mode = evaluation AND existing_only = ultrasonic AND (mapping = 2d OR mapping = 3d))
- THEN evaluation_blocker = fixed_proximity_only_geometric_mapping
- Explanation: Under this project scope, ordinary fixed ultrasonic proximity modules alone are not accepted as a geometric mapping system; rotating or specialized sonar mapping is outside this model.
- Source IDs: SRC01, POLICY01

### R036 — priority 80, effective salience 38

- IF (((candidate_sensor = ir_reflectance OR existing_sensor = ir_reflectance) OR requirement = line_detection) AND risk = line_detection)
- THEN warning = reflectance_low_contrast; verification_needed = line_contrast_measurement
- Explanation: Verify that line and floor readings can actually be distinguished.
- Source IDs: SRC03

### R037 — priority 80, effective salience 37

- IF ((candidate_sensor = lidar_2d OR existing_sensor = lidar_2d) AND requirement = vertical_coverage)
- THEN warning = single_scan_plane; verification_needed = vertical_coverage
- Explanation: A single 2D scan plane can miss obstacles outside that plane.
- Source IDs: SRC01

### R038 — priority 80, effective salience 36

- IF ((candidate_sensor = depth_camera OR existing_sensor = depth_camera) AND risk = optical_detection)
- THEN warning = depth_optical_surfaces; verification_needed = depth_model_target_test
- Explanation: Depth camera performance on reflective and transparent targets depends on the model and technology.
- Source IDs: SRC01

### R039 — priority 80, effective salience 34

- IF (candidate_sensor = optical_tof OR existing_sensor = optical_tof)
- THEN verification_needed = tof_range_and_fov
- Explanation: Verify the actual ToF module range, target response and field of view.
- Source IDs: SRC04

### R040 — priority 80, effective salience 35

- IF ((candidate_sensor = ultrasonic OR existing_sensor = ultrasonic) AND (mapping = 2d OR mapping = 3d))
- THEN warning = ultrasonic_limited_geometry
- Explanation: Ordinary fixed proximity sensors have limited geometric detail; they can still be useful as complements.
- Source IDs: SRC01

## Fusion

### R041 — priority 60, effective salience 10

- IF (requirement = odometry AND candidate_sensor = wheel_encoder AND candidate_sensor = imu)
- THEN fusion_candidate = encoder_imu; verification_needed = calibration_and_time_sync
- Explanation: Consider complementary encoder and IMU integration; verify calibration, time synchronization and measurement quality.
- Source IDs: SRC02

### R042 — priority 60, effective salience 9

- IF (candidate_sensor = lidar_2d AND fusion_candidate = encoder_imu AND (mapping = 2d OR navigation_type = predefined_map))
- THEN candidate_configuration = lidar_odometry
- Explanation: A planar geometric sensing and odometry combination is worth evaluating.
- Source IDs: SRC01, SRC02

### R043 — priority 60, effective salience 5

- IF (visual_localization_candidate = yes AND fusion_candidate = encoder_imu)
- THEN candidate_configuration = visual_odometry
- Explanation: Consider a visual localization candidate with complementary motion sensors.
- Source IDs: SRC01, SRC02

### R044 — priority 60, effective salience 4

- IF (candidate_sensor = depth_camera AND fusion_candidate = encoder_imu)
- THEN candidate_configuration = depth_odometry
- Explanation: Consider spatial depth sensing with wheel and inertial motion measurements.
- Source IDs: SRC01, SRC02

### R045 — priority 60, effective salience 8

- IF ((candidate_sensor = lidar_2d OR existing_sensor = lidar_2d) AND risk = optical_detection AND supports_local_proximity = ultrasonic)
- THEN candidate_sensor = ultrasonic; candidate_configuration = lidar_ultrasonic; verification_needed = complementary_target_test
- Explanation: Ultrasonic sensing may complement optical detection on some difficult targets; performance needs testing.
- Source IDs: SRC01

### R046 — priority 60, effective salience 7

- IF ((candidate_sensor = lidar_2d OR existing_sensor = lidar_2d) AND requirement = vertical_coverage AND supports_spatial_depth = depth_camera)
- THEN candidate_sensor = depth_camera; candidate_configuration = lidar_depth; verification_needed = vertical_coverage
- Explanation: Consider additional depth sensing for obstacles above or below a scan plane.
- Source IDs: SRC01

### R047 — priority 60, effective salience 6

- IF (candidate_configuration = line_basic AND obstacle_detection = required AND candidate_sensor = ultrasonic)
- THEN candidate_configuration = line_proximity
- Explanation: Consider local proximity sensing in addition to line detection; actual obstacle coverage still needs validation.
- Source IDs: SRC01, SRC03

### R048 — priority 60, effective salience 11

- IF (mapping = 2d AND requirement = colour_vision AND candidate_sensor = lidar_2d AND candidate_sensor = rgb_camera)
- THEN candidate_configuration = lidar_rgb
- Explanation: Geometric scanning and RGB imaging can address different requirements.
- Source IDs: SRC01

### R049 — priority 60, effective salience 2

- IF fusion_candidate = encoder_imu
- THEN fusion_method = ekf
- Explanation: An EKF-based odometry integration approach is a candidate for compatible measurements.
- Source IDs: SRC02

### R050 — priority 60, effective salience 3

- IF (requirement = robustness_review AND (fusion_candidate = encoder_imu OR candidate_configuration = lidar_ultrasonic OR candidate_configuration = lidar_depth OR candidate_configuration = lidar_rgb))
- THEN verification_needed = independent_failure_modes
- Explanation: Complementary sensing should be reviewed for common and distinct failure modes rather than presumed robust.
- Source IDs: POLICY01

## Constraints

### R051 — priority 100, effective salience 70

- IF (mode = evaluation AND existing_configuration_known = yes AND processing_fit = fails)
- THEN evaluation_blocker = processing
- Explanation: Verified processing demand exceeds the available capacity.
- Source IDs: POLICY01

### R052 — priority 100, effective salience 69

- IF (mode = evaluation AND existing_configuration_known = yes AND budget_fit = fails)
- THEN evaluation_blocker = budget
- Explanation: Verified cost exceeds the mandatory budget.
- Source IDs: POLICY01

### R053 — priority 100, effective salience 68

- IF (mode = evaluation AND existing_configuration_known = yes AND power_fit = fails)
- THEN evaluation_blocker = power
- Explanation: Verified power demand exceeds the mandatory limit.
- Source IDs: POLICY01

### R054 — priority 100, effective salience 67

- IF (mode = evaluation AND existing_configuration_known = yes AND mounting_fit = fails)
- THEN evaluation_blocker = mounting
- Explanation: Verified mounting requirements cannot be met.
- Source IDs: POLICY01

### R055 — priority 100, effective salience 66

- IF (mode = evaluation AND existing_configuration_known = yes AND hardware_compatibility = incompatible)
- THEN evaluation_blocker = hardware_interface
- Explanation: Verified interface incompatibility blocks the assessed installed configuration.
- Source IDs: POLICY01

### R056 — priority 100, effective salience 65

- IF (mode = evaluation AND existing_configuration_known = yes AND coverage_fit = fails)
- THEN evaluation_blocker = coverage
- Explanation: A verified mandatory coverage requirement is not met.
- Source IDs: POLICY01

### R057 — priority 100, effective salience 64

- IF (mode = evaluation AND existing_configuration_known = yes AND (safety_verification = unknown OR safety_verification = not_verified))
- THEN evaluation_status = provisional; verification_needed = safety_performance
- Explanation: Safety-related performance has not been verified; no deployment approval is possible.
- Source IDs: POLICY01

### R058 — priority 40, effective salience 1

- IF (budget = low OR power_availability = limited OR mounting_space = limited)
- THEN preference_policy = prefer_simpler_feasible; verification_needed = resource_specifications
- Explanation: Limited budget, power or mounting space motivates simpler feasible candidates; check actual model resources rather than automatically rejecting a sensor.
- Source IDs: POLICY01

## Missing Info

### R059 — priority 65, effective salience 21

- IF (((candidate_sensor = lidar_2d OR existing_sensor = lidar_2d) OR (candidate_sensor = depth_camera OR existing_sensor = depth_camera) OR (candidate_sensor = optical_tof OR existing_sensor = optical_tof)) AND transparent_obstacles = unknown)
- THEN question_needed = transparent_obstacles
- Explanation: Transparency can affect the optical candidates under investigation.
- Source IDs: POLICY01

### R060 — priority 65, effective salience 20

- IF (((candidate_sensor = rgb_camera OR existing_sensor = rgb_camera) OR requirement = colour_vision OR object_recognition = required OR requirement = odometry) AND lighting = unknown)
- THEN question_needed = lighting
- Explanation: Lighting helps evaluate passive visual sensing options.
- Source IDs: POLICY01

### R061 — priority 65, effective salience 19

- IF ((candidate_sensor = wheel_encoder OR existing_sensor = wheel_encoder) AND floor_condition = unknown)
- THEN question_needed = floor_condition
- Explanation: Floor conditions help assess wheel odometry reliability.
- Source IDs: POLICY01

### R062 — priority 65, effective salience 18

- IF ((candidate_sensor = lidar_2d OR candidate_sensor = rgb_camera OR candidate_sensor = depth_camera OR candidate_sensor = ultrasonic OR candidate_sensor = ir_reflectance OR candidate_sensor = imu OR candidate_sensor = wheel_encoder OR candidate_sensor = optical_tof OR existing_configuration_known = yes) AND budget = unknown)
- THEN question_needed = budget
- Explanation: Budget information is needed before economic feasibility can be assessed.
- Source IDs: POLICY01

### R063 — priority 65, effective salience 17

- IF (((candidate_sensor = rgb_camera OR existing_sensor = rgb_camera) OR (candidate_sensor = depth_camera OR existing_sensor = depth_camera)) AND processing_capacity = unknown)
- THEN question_needed = processing_capacity
- Explanation: Vision and depth processing require workload and controller checks.
- Source IDs: POLICY01

### R064 — priority 65, effective salience 16

- IF (requirement = line_detection AND line_contrast = unknown)
- THEN question_needed = line_contrast
- Explanation: Measured line contrast is necessary for assessing reflectance sensing.
- Source IDs: POLICY01

## Additional Questions

### R071 — priority 65, effective salience 15

- IF (requirement = mapping AND mapping = unknown)
- THEN question_needed = mapping
- Explanation: Map dimensionality is unresolved and determines appropriate sensing candidates.
- Source IDs: POLICY01

### R072 — priority 100, effective salience 63

- IF (requirement = mapping AND mapping = none)
- THEN requirement_conflict = exploration_mapping_none
- Explanation: In the defined exploration use case, no mapping conflicts with the inferred mapping requirement; clarify the objective.
- Source IDs: POLICY01

### R073 — priority 65, effective salience 14

- IF (mode = evaluation AND existing_configuration_known = no)
- THEN question_needed = existing_sensors
- Explanation: Evaluation requires knowing what sensors are actually installed.
- Source IDs: POLICY01

### R074 — priority 65, effective salience 13

- IF ((human_interaction = frequent OR operating_speed = high OR navigation_type = exploration) AND obstacle_detection = unknown)
- THEN question_needed = obstacle_detection
- Explanation: Clarify obstacle detection needs when the operating scenario makes them important.
- Source IDs: POLICY01

### R075 — priority 65, effective salience 12

- IF (requirement = odometry AND localization_accuracy = unknown)
- THEN question_needed = localization_accuracy
- Explanation: A localization accuracy target is needed for meaningful later feasibility checks.
- Source IDs: POLICY01

### R076 — priority 80, effective salience 42

- IF (risk = passive_vision AND (requirement = colour_vision OR object_recognition = required) AND candidate_sensor = rgb_camera)
- THEN verification_needed = illumination_or_active_vision
- Explanation: Do not drop a required colour/recognition function simply because passive vision is at risk; investigate lighting or suitable vision mitigations.
- Source IDs: SRC01, POLICY01

## Deferred rules (Phase 5)

- R065: Mark a particular configuration feasible only after mandatory checks pass.
- R066: Mark individual configuration candidates provisional if necessary evidence is missing.
- R067: Rank individually evaluated feasible configurations by preferences.
- R068: Return other feasible configurations as alternatives.
- R069: Explain infeasibility only after the candidate search and mandatory checks are complete.
- R070: Assemble the final consultation recommendation from actual evidence and traces.
