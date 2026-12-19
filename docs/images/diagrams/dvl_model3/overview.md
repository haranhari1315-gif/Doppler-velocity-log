# dvl_model3: model overview

Generated automatically from the .slx file by `slx_to_diagrams.py`.


## (top level)

| Block | Type | Key parameters |
|---|---|---|
| Vehicle Motion | SubSystem |  |
| DVL_Velocity_Solver | SubSystem |  |
| IMU_Model | SubSystem |  |
| Dropout_gate | SubSystem |  |
| gate_mult | Product |  |
| Scope_valid | Scope |  |
| Scope_imu | Scope |  |
| DeadReckoning | SubSystem |  |
| V_check | Sum | Inputs = +- |
| Scope_v_err | Scope |  |
| Kalman_Filter | SubSystem |  |
| Scope_pos | Scope |  |
| pos_err | Sum | Inputs = +- |
| Scope_bhat | Scope |  |
| Scope_poserr | Scope |  |
| KF_Position | SubSystem |  |
| Mux | Mux | Inputs = 2 |
| Scope_kf_compare | Scope |  |
| To Workspace | ToWorkspace | VariableName = errs, SampleTime = -1 |
| kf_err | Sum | Inputs = +- |

## /DVL_Velocity_Solver

| Block | Type | Key parameters |
|---|---|---|
| Acoustic channel | SubSystem |  |
| fd_true_all | Scope |  |
| Receiver | SubSystem |  |
| power_all | Scope |  |
| to_speed | Gain | Gain = 1500/(2*300e3) |
| err_v | Gain | Gain = [0.25 0.25 -0.25 -0.25], Multiplication = Matrix(K*u) |
| solve_v | Gain | Gain = [1 -1 0 0;0 0 1 -1;0.2887 0.2887 0.2887 , Multiplication = Matrix(K*u) |
| Scope_err | Scope |  |
| Scope_v | Scope |  |

## /DVL_Velocity_Solver/Acoustic channel

| Block | Type | Key parameters |
|---|---|---|
| Acoustic_channel | SubSystem |  |

## /DVL_Velocity_Solver/Acoustic channel/Acoustic_channel

| Block | Type | Key parameters |
|---|---|---|
| beam_matrix | Gain | Gain = [0.5 0 0.866;-0.5 0 0.866; 0 0.5 0.866;0, Multiplication = Matrix(K*u) |
| Demux | Demux |  |
| beam1 | SubSystem |  |
| beam2 | SubSystem |  |
| beam3 | SubSystem |  |
| beam4 | SubSystem |  |
| Mux_I | Mux |  |
| Mux_Q | Mux |  |
| Mux_fd | Mux |  |

## /DVL_Velocity_Solver/Acoustic channel/Acoustic_channel/beam1

| Block | Type | Key parameters |
|---|---|---|
| Doppler_gain | Gain | Gain = 2*300e3/1500 |
| Bubble_Step | Step | Time = 6, InitialValue = 1, FinalValue = 0.05, SampleTime = 0 |
| No_bubble | Constant |  |
| two_pi | Gain | Gain = 2*pi |
| bubble_Switch | ManualSwitch |  |
| phase | Integrator |  |
| cos_phi | Trigonometry | Operator = cos |
| sin_phi | Trigonometry |  |
| path_loss | Gain | Gain = 0.5 |
| Noise_I | RandomNumber | Variance = 0.01, SampleTime = 0.0001 |
| Prod_I | Product |  |
| Noise_Q | RandomNumber | Variance = 0.01, SampleTime = 0.0001 |
| Prod_Q | Product |  |
| Add_I | Sum |  |
| Add_Q | Sum |  |

## /DVL_Velocity_Solver/Acoustic channel/Acoustic_channel/beam2

| Block | Type | Key parameters |
|---|---|---|
| Doppler_gain | Gain | Gain = 2*300e3/1500 |
| Bubble_Step | Step | Time = 6, InitialValue = 1, FinalValue = 0.05, SampleTime = 0 |
| No_bubble | Constant |  |
| two_pi | Gain | Gain = 2*pi |
| bubble_Switch | ManualSwitch |  |
| phase | Integrator |  |
| cos_phi | Trigonometry | Operator = cos |
| sin_phi | Trigonometry |  |
| path_loss | Gain | Gain = 0.5 |
| Noise_I | RandomNumber | Variance = 0.01, SampleTime = 0.0001 |
| Prod_I | Product |  |
| Noise_Q | RandomNumber | Variance = 0.01, SampleTime = 0.0001 |
| Prod_Q | Product |  |
| Add_I | Sum |  |
| Add_Q | Sum |  |

## /DVL_Velocity_Solver/Acoustic channel/Acoustic_channel/beam3

| Block | Type | Key parameters |
|---|---|---|
| Doppler_gain | Gain | Gain = 2*300e3/1500 |
| Bubble_Step | Step | Time = 6, InitialValue = 1, FinalValue = 0.05, SampleTime = 0 |
| No_bubble | Constant |  |
| two_pi | Gain | Gain = 2*pi |
| bubble_Switch | ManualSwitch |  |
| phase | Integrator |  |
| cos_phi | Trigonometry | Operator = cos |
| sin_phi | Trigonometry |  |
| path_loss | Gain | Gain = 0.5 |
| Noise_I | RandomNumber | Variance = 0.01, SampleTime = 0.0001 |
| Prod_I | Product |  |
| Noise_Q | RandomNumber | Variance = 0.01, SampleTime = 0.0001 |
| Prod_Q | Product |  |
| Add_I | Sum |  |
| Add_Q | Sum |  |

## /DVL_Velocity_Solver/Acoustic channel/Acoustic_channel/beam4

| Block | Type | Key parameters |
|---|---|---|
| Doppler_gain | Gain | Gain = 2*300e3/1500 |
| Bubble_Step | Step | Time = 6, InitialValue = 1, FinalValue = 0.05, SampleTime = 0 |
| No_bubble | Constant |  |
| two_pi | Gain | Gain = 2*pi |
| bubble_Switch | ManualSwitch |  |
| phase | Integrator |  |
| cos_phi | Trigonometry | Operator = cos |
| sin_phi | Trigonometry |  |
| path_loss | Gain | Gain = 0.5 |
| Noise_I | RandomNumber | Variance = 0.01, SampleTime = 0.0001 |
| Prod_I | Product |  |
| Noise_Q | RandomNumber | Variance = 0.01, SampleTime = 0.0001 |
| Prod_Q | Product |  |
| Add_I | Sum |  |
| Add_Q | Sum |  |

## /DVL_Velocity_Solver/Receiver

| Block | Type | Key parameters |
|---|---|---|
| Demux_I | Demux |  |
| Demux_Q | Demux |  |
| RX_Beam1 | SubSystem |  |
| RX_Beam2 | SubSystem |  |
| RX_Beam3 | SubSystem |  |
| RX_Beam4 | SubSystem |  |
| Mux_f_est | Mux |  |
| Mux_power | Mux |  |

## /DVL_Velocity_Solver/Receiver/RX_Beam1

| Block | Type | Key parameters |
|---|---|---|
| ADC_I | ZeroOrderHold | SampleTime = 0.0001 |
| ADC_Q | ZeroOrderHold | SampleTime = 0.0001 |
| IQ_to_Z | RealImagToComplex |  |
| z_delay | UnitDelay | SampleTime = -1 |
| conj_z | Math | Operator = conj |
| pulse_pair | Product |  |
| Avg | DiscreteFir | Coefficients = ones(1,1000)/1000 |
| mag_angle | ComplexToMagnitudeAngle |  |
| to_Hz | Gain | Gain = 1/(2*pi*0.0001) |

## /DVL_Velocity_Solver/Receiver/RX_Beam2

| Block | Type | Key parameters |
|---|---|---|
| ADC_I | ZeroOrderHold | SampleTime = 0.0001 |
| ADC_Q | ZeroOrderHold | SampleTime = 0.0001 |
| IQ_to_Z | RealImagToComplex |  |
| z_delay | UnitDelay | SampleTime = -1 |
| conj_z | Math | Operator = conj |
| pulse_pair | Product |  |
| Avg | DiscreteFir | Coefficients = ones(1,1000)/1000 |
| mag_angle | ComplexToMagnitudeAngle |  |
| to_Hz | Gain | Gain = 1/(2*pi*0.0001) |

## /DVL_Velocity_Solver/Receiver/RX_Beam3

| Block | Type | Key parameters |
|---|---|---|
| ADC_I | ZeroOrderHold | SampleTime = 0.0001 |
| ADC_Q | ZeroOrderHold | SampleTime = 0.0001 |
| IQ_to_Z | RealImagToComplex |  |
| z_delay | UnitDelay | SampleTime = -1 |
| conj_z | Math | Operator = conj |
| pulse_pair | Product |  |
| Avg | DiscreteFir | Coefficients = ones(1,1000)/1000 |
| mag_angle | ComplexToMagnitudeAngle |  |
| to_Hz | Gain | Gain = 1/(2*pi*0.0001) |

## /DVL_Velocity_Solver/Receiver/RX_Beam4

| Block | Type | Key parameters |
|---|---|---|
| ADC_I | ZeroOrderHold | SampleTime = 0.0001 |
| ADC_Q | ZeroOrderHold | SampleTime = 0.0001 |
| IQ_to_Z | RealImagToComplex |  |
| z_delay | UnitDelay | SampleTime = -1 |
| conj_z | Math | Operator = conj |
| pulse_pair | Product |  |
| Avg | DiscreteFir | Coefficients = ones(1,1000)/1000 |
| mag_angle | ComplexToMagnitudeAngle |  |
| to_Hz | Gain | Gain = 1/(2*pi*0.0001) |

## /DeadReckoning

| Block | Type | Key parameters |
|---|---|---|
| cos_yaw | Trigonometry | Operator = cos |
| sin_yaw | Trigonometry |  |
| Demux_V | Demux |  |
| Pa | Product |  |
| Pb | Product |  |
| Pc | Product |  |
| Pd | Product |  |
| Add_E | Sum |  |
| Add_N | Sum | Inputs = +- |
| Mux_pos | Mux | Inputs = 3 |
| dead_reck | Integrator |  |

## /Dropout_gate

| Block | Type | Key parameters |
|---|---|---|
| Step_off | Step | Time = 10, SampleTime = 0 |
| Const_1 | Constant |  |
| Step_on | Step | Time = 20, SampleTime = 0 |
| Gate_Sum | Sum | Inputs = +-+ |
| Step_start | Step | Time = 0.2, SampleTime = 0 |
| Gate_prod | Product |  |

## /IMU_Model

| Block | Type | Key parameters |
|---|---|---|
| Bias | Constant | Value = [0.02 0.02 0.02] |
| Noise | Reference |  |
| State-Space | StateSpace | A = -20*eye(3), B = 20*eye(3), C = -20*eye(3), D = 20*eye(3) |
| IMU_Sum | Sum | Inputs = +++ |

## /KF_Position

| Block | Type | Key parameters |
|---|---|---|
| cos_yaw1 | Trigonometry | Operator = cos |
| sin_yaw1 | Trigonometry |  |
| Demux_V1 | Demux |  |
| Pa1 | Product |  |
| Pb1 | Product |  |
| Pc1 | Product |  |
| Pd1 | Product |  |
| Add_E1 | Sum |  |
| Add_N1 | Sum | Inputs = +- |
| kf_pos | Integrator |  |
| Mux_pos1 | Mux | Inputs = 3 |

## /Kalman_Filter

| Block | Type | Key parameters |
|---|---|---|
| int_v | Integrator |  |
| e_calc | Sum | Inputs = +- |
| gate_e | Product |  |
| L1 | Gain | Gain = 3 |
| L2 | Gain | Gain = -2.25 |
| int_b | Integrator |  |
| v_dot | Sum | Inputs = +-+ |

## /Vehicle Motion

| Block | Type | Key parameters |
|---|---|---|
| v_sway | Constant | Value = 0 |
| r_turn | Step | Time = 20, FinalValue = 0.05, SampleTime = 0 |
| u_forward | Step | Time = 5, InitialValue = 1, FinalValue = 2, SampleTime = 0 |
| w_heave | Constant | Value = 0 |
| int_psi | Integrator |  |
| Mux_vel | Mux | Inputs = 3 |
| cos_psi | Trigonometry | Operator = cos |
| sin_psi | Trigonometry |  |
| P1 | Product |  |
| P2 | Product |  |
| P3 | Product |  |
| P4 | Product |  |
| Add_E | Sum |  |
| Add_N | Sum | Inputs = +- |
| int_D | Integrator |  |
| int_E | Integrator |  |
| int_N | Integrator |  |
| Mux_pos | Mux | Inputs = 3 |
| Scope | Scope |  |
