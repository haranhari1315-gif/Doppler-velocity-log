# Architecture of the DVL model

This page explains each part of `dvl_model3.slx`. The pictures are redrawn from the `.slx` file (see [HOW_DIAGRAMS_WERE_MADE.md](HOW_DIAGRAMS_WERE_MADE.md)). A table of every block and its main parameters is in [overview.md](images/diagrams/dvl_model3/overview.md).

![Top level](images/diagrams/dvl_model3/top_level.png)

All models use a fixed step of 0.0001 s (10 kHz) and run for 30 s (`dvl_model.slx` runs for 10 s).

## 1. Baseline DVL

**Vehicle Motion** gives the true body velocity `v_body`, the true position `pos_true` and the heading `yaw`. The forward speed is a step from 1 m/s to 2 m/s at t = 5 s (sway and heave are 0), and the yaw rate steps to 0.05 rad/s at t = 20 s, so the vehicle starts a gentle turn after 20 s. ([diagram](images/diagrams/dvl_model3/Vehicle_Motion.png))

**Acoustic channel** has one sub-model for each of the four beams ([beam 1](images/diagrams/dvl_model3/DVL_Velocity_Solver_Acoustic_channel_Acoustic_channel_beam1.png)). In a beam, the beam velocity goes through the Doppler gain to give the Doppler shift `fd_true`. This is multiplied by 2π and integrated to get the phase, and the cosine and sine of the phase give the in-phase (I) and quadrature (Q) signals. A path-loss gain and random noise are added. The beam also has a bubble-test input (a manual switch choosing between a constant 1 and a step from 1 to 0.05 at 6 s).

**Receiver** has one sub-model for each beam ([RX beam 1](images/diagrams/dvl_model3/DVL_Velocity_Solver_Receiver_RX_Beam1.png)). I and Q are sampled by zero-order holds and joined into a complex signal. The pulse-pair method multiplies each sample with the conjugate of the previous sample. The result is averaged by a Discrete FIR Filter with coefficients `ones(1,1000)/1000`. The magnitude is the echo power and the angle, after a gain to Hz, is the estimated Doppler frequency `f_est`.

**Velocity solver** (inside [DVL_Velocity_Solver](images/diagrams/dvl_model3/DVL_Velocity_Solver.png)): `to_speed` changes each Doppler frequency into a beam speed (gain `1500/(2*300e3)`, that is sound speed 1500 m/s and carrier 300 kHz), `solve_v` (matrix gain `[1 -1 0 0; 0 0 1 -1; 0.2887 0.2887 0.2887 0.2887]`) combines the four beam speeds into the three-axis velocity `v_est`, and `err_v` (matrix gain `[0.25 0.25 -0.25 -0.25]`) gives the error velocity. `Scope_v` and `Scope_err` show the results.

## 2. Simple DVL (dead reckoning)

**Dropout_gate** makes the signal `valid`: it is 0 for the first 0.2 s and from 10 s to 20 s, and 1 otherwise. The block `gate_mult` multiplies the DVL velocity by `valid`. ([diagram](images/diagrams/dvl_model3/Dropout_gate.png))

**DeadReckoning** rotates the gated velocity by the yaw angle and integrates it: `N = vx cos(yaw) − vy sin(yaw)`, `E = vx sin(yaw) + vy cos(yaw)`, `D = vz`. ([diagram](images/diagrams/dvl_model3/DeadReckoning.png)) The block `pos_err` subtracts the true position from the result.

## 3. Improved DVL

**IMU_Model** gives `a_imu = a_true + bias + noise`. The true acceleration comes from a State-Space block with `A = −20·I`, `B = 20·I`, `C = −20·I`, `D = 20·I` (a filtered derivative of `v_body`). A constant bias of 0.02 m/s² and Band-Limited White Noise are added. ([diagram](images/diagrams/dvl_model3/IMU_Model.png))

**Kalman_Filter** has three inputs (DVL velocity, `valid`, `a_imu`) and two outputs (`b_hat` and `v_hat`). ([diagram](images/diagrams/dvl_model3/Kalman_Filter.png))

```
e = valid * (v_meas - v_hat)                     (e_calc, gate_e)
d(v_hat)/dt = a_imu - b_hat + L1 * e             (v_dot, int_v),  L1 = 3
d(b_hat)/dt = -L2 * e                            (int_b),         L2 = 2.25
```

While the DVL is valid, `e` corrects the velocity and the bias is learned. When `valid = 0`, `e = 0`, so `b_hat` stays at its last value and `v_hat` keeps integrating `a_imu − b_hat`.

**KF_Position** rotates `v_hat` by the yaw angle and integrates it, the same way as DeadReckoning. ([diagram](images/diagrams/dvl_model3/KF_Position.png)) The block `kf_err` subtracts the true position.

## 4. Comparison

`pos_err` (simple DVL) and `kf_err` (improved DVL) are joined by a Mux, shown in `Scope_kf_compare` and saved by `To Workspace` as `out.errs` (300001 × 6).
