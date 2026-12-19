# Development of a Doppler Velocity Log (DVL)

A four-beam DVL simulation in MATLAB Simulink, and an IMU-aided Kalman-type filter that keeps the position error small when the DVL signal is lost.

Everything is built from Simulink blocks (no custom code inside the models) and was run in MATLAB Online.

> **You do not need MATLAB to look at this project.** Every model has been redrawn as PNG and SVG block diagrams in [`docs/images/diagrams`](docs/images/diagrams). See [How to view the models](#how-to-view-the-models-without-matlab).

## The problem

A DVL measures **velocity**, not position. The position is found by adding up the velocity over time (dead reckoning), so any velocity error is added up too. If the echo is weak or the seabed signal is lost, there is no velocity at all and the position error grows by the full vehicle speed.

## What I built

1. **Baseline DVL.** Vehicle Motion, a four-beam Acoustic Channel (Doppler shift, baseband I/Q), a pulse-pair Receiver, and a Velocity Solver.
2. **Simple navigation (the old DVL).** The DVL velocity is rotated by the yaw angle and integrated. A gate switches the DVL velocity off from 10 s to 20 s to emulate signal loss.
3. **Improved DVL.** An IMU model (true acceleration + 0.02 m/s² bias + noise) and a Kalman-type filter made with blocks. It learns the IMU bias while the DVL is valid and keeps going on the bias-corrected IMU when the DVL is lost.

### Filter equations

```
e        = valid * (v_meas - v_hat)
d(v_hat)/dt = a_imu - b_hat + L1 * e
d(b_hat)/dt = -L2 * e          L1 = 3,  L2 = 2.25   ->  s^2 + 3s + 2.25 = (s + 1.5)^2
```

`valid` is 1 when the DVL works and 0 during signal loss, so `e = 0`, `b_hat` is frozen and the IMU carries the velocity.

## System overview

```mermaid
flowchart LR
    VM["Vehicle Motion<br/>v_body, pos_true, yaw"]
    DVL["DVL_Velocity_Solver<br/>Acoustic channel, Receiver, Solver"]
    GATE["Dropout_gate<br/>valid (0 from 10 s to 20 s)"]
    GM(("x gate_mult"))
    DR["DeadReckoning<br/>(old DVL)"]
    IMU["IMU_Model<br/>acceleration + bias + noise"]
    KF["Kalman_Filter<br/>v_hat, b_hat"]
    KFP["KF_Position<br/>(improved DVL)"]
    PE(("pos_err"))
    KE(("kf_err"))
    MUX["Mux"]
    OUT[("To Workspace<br/>out.errs")]

    VM -- v_body --> DVL
    DVL -- v_est --> GM
    GATE -- valid --> GM
    GM -- v_meas --> DR
    VM -- yaw --> DR
    DR --> PE
    VM -- pos_true --> PE
    VM -- v_body --> IMU
    IMU -- a_imu --> KF
    GM -- v_meas --> KF
    GATE -- valid --> KF
    KF -- v_hat --> KFP
    VM -- yaw --> KFP
    KFP --> KE
    VM -- pos_true --> KE
    PE --> MUX
    KE --> MUX
    MUX --> OUT
```

The connections above were read from `dvl_model3.slx` itself. The full block diagrams are below.

## Model files

| File | What it contains | Stop time | Block diagrams |
|---|---|---|---|
| `dvl_model.slx` | Baseline DVL and simple dead-reckoning navigation with a gate | 10 s | [diagrams](docs/images/diagrams/dvl_model) |
| `dvl_model2.slx` | Adds the 10 s to 20 s dropout gate, the IMU model, the Kalman-type filter and the comparison scopes (all blocks on one level) | 30 s | [diagrams](docs/images/diagrams/dvl_model2) |
| `dvl_model3.slx` | Same as model 2, grouped into subsystems so it is easier to read. Results are identical. | 30 s | [diagrams](docs/images/diagrams/dvl_model3) |

All three use a fixed step of 0.0001 s (10 kHz). The `.slx` files are in `DVL_Project/`.

## Block diagrams

Final model (`dvl_model3`), redrawn from the `.slx` file:

![dvl_model3 top level](docs/images/diagrams/dvl_model3/top_level.png)

Each subsystem has its own diagram (open the folder for all of them):

| Subsystem | Diagram |
|---|---|
| Vehicle Motion | [Vehicle_Motion.png](docs/images/diagrams/dvl_model3/Vehicle_Motion.png) |
| DVL_Velocity_Solver | [DVL_Velocity_Solver.png](docs/images/diagrams/dvl_model3/DVL_Velocity_Solver.png) |
| Acoustic channel (four beams) | [Acoustic channel](docs/images/diagrams/dvl_model3/DVL_Velocity_Solver_Acoustic_channel_Acoustic_channel.png), [beam 1](docs/images/diagrams/dvl_model3/DVL_Velocity_Solver_Acoustic_channel_Acoustic_channel_beam1.png) |
| Receiver (four beams) | [Receiver](docs/images/diagrams/dvl_model3/DVL_Velocity_Solver_Receiver.png), [RX beam 1](docs/images/diagrams/dvl_model3/DVL_Velocity_Solver_Receiver_RX_Beam1.png) |
| Dropout_gate | [Dropout_gate.png](docs/images/diagrams/dvl_model3/Dropout_gate.png) |
| DeadReckoning | [DeadReckoning.png](docs/images/diagrams/dvl_model3/DeadReckoning.png) |
| IMU_Model | [IMU_Model.png](docs/images/diagrams/dvl_model3/IMU_Model.png) |
| Kalman_Filter | [Kalman_Filter.png](docs/images/diagrams/dvl_model3/Kalman_Filter.png) |
| KF_Position | [KF_Position.png](docs/images/diagrams/dvl_model3/KF_Position.png) |

A block-by-block parameter table for each model is in `overview.md` inside each diagrams folder, for example [dvl_model3/overview.md](docs/images/diagrams/dvl_model3/overview.md). More explanation is in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

Real Simulink screenshots are in [docs/images/screenshots](docs/images/screenshots).

## Results

Position error with the DVL signal lost from 10 s to 20 s (simple DVL against improved DVL):

![Old DVL with 10 s signal loss](docs/images/results/old_dvl_signal_loss.png)

![Position error, full scale](docs/images/results/error_comparison_full_scale.png)

![Position error, zoomed](docs/images/results/error_comparison_zoomed.png)

Signals inside the improved DVL (gate, IMU output, bias estimate, velocity error):

![Improved DVL signals](docs/images/results/improved_dvl_signals.png)

| Signal loss | Max error, simple DVL | Max error, improved DVL | Reduction | RMS, simple | RMS, improved |
|---|---|---|---|---|---|
| 10 s | 20.26 m | 0.60 m | 97.0 % | 13.52 m | 0.38 m |
| 15 s | 30.18 m | 1.04 m | 96.6 % | 19.80 m | 0.65 m |
| 20 s | 39.74 m | 1.46 m | 96.3 % | 25.76 m | 0.90 m |

The total position error is `sqrt(north^2 + east^2 + down^2)`, calculated from `out.errs` (300001 rows, 6 columns: three for the simple DVL, three for the improved DVL).

## How to view the models without MATLAB

- Look at the PNG and SVG diagrams in [`docs/images/diagrams`](docs/images/diagrams). GitHub shows them directly in the browser.
- These diagrams were produced from the `.slx` files by [`tools/slx_to_diagrams.py`](tools/slx_to_diagrams.py). An `.slx` file is a zip package of XML, so block positions, parameters and wiring can be read without MATLAB. See [docs/HOW_DIAGRAMS_WERE_MADE.md](docs/HOW_DIAGRAMS_WERE_MADE.md) for how it works and what its limits are.

## How to run the models (needs MATLAB)

1. Open `dvl_model3.slx` in MATLAB Simulink (it needs Simulink and the DSP System Toolbox, because the receiver uses the Discrete FIR Filter block).
2. Press Run (stop time 30 s). To change the signal loss, edit the Step times in the `Dropout_gate` subsystem.
3. After the run, the errors are in `out.errs`. Then:

```matlab
errs = out.errs;
dr = errs(:,1:3); kf = errs(:,4:6);
drn = sqrt(sum(dr.^2,2)); kfn = sqrt(sum(kf.^2,2));
fprintf('Max error DR %.2f m  KF %.2f m\n', max(drn), max(kfn));
```

## Repository layout

```
DVL_Project/            Simulink models (dvl_model, dvl_model2, dvl_model3)
docs/
  DVL_Project_Report.pdf  full project report
  ARCHITECTURE.md       what each subsystem does
  HOW_DIAGRAMS_WERE_MADE.md
  images/
    diagrams/           block diagrams redrawn from the .slx files
    results/            result plots
    screenshots/        real Simulink screenshots
tools/slx_to_diagrams.py   redraws .slx block diagrams without MATLAB
LICENSE
```

## Project report

The full report (theory, design, results and discussion) is in [docs/DVL_Project_Report.pdf](docs/DVL_Project_Report.pdf).

## Limitations

- Everything is a simulation. The signal loss is made by a gate, and the IMU model has only a constant bias and white noise.
- The filter gains are fixed, so it is a steady-state Kalman-type filter, not a full time-varying Kalman filter.
- A velocity sensor cannot remove a position error that has already built up, so the error stays after the DVL returns.
- The beam models also contain a bubble-test input (a manual switch with a step in `Bubble_Step`). No bubble experiment is reported here.

## Future work

- Make the trust in the DVL depend on the error velocity and echo power instead of a plain on/off signal.
- Add a chirp signal and matched filter for weak echoes.
- Add a depth sensor, a full Kalman filter, and tests with real DVL and IMU data.

## Author

Hariharan K, B.E. Electronics and Communication Engineering.

## License

Released under the MIT License. See [LICENSE](LICENSE).
