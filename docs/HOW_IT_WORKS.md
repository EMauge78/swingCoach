# How Swing Cam rates a swing (one-pager)

Swing Cam is a practice aid. Every number comes from one phone camera and a pose-estimation model, and most target ranges are coaching **rules of thumb**, not validated tour standards. Treat the colours as prompts to look, not verdicts. The same content is in the app under the **Guide** tab, which is generated from the code so it cannot drift.

## 1. Pipeline

1. **Record or import.** The strike sound marks impact. The clip around it is kept.
2. **Pose estimate.** MediaPipe Pose Landmarker (Lite / Full / Heavy) finds 33 body points on every frame, with 2D positions and a 3D estimate. It runs on the phone. Nothing is uploaded.
3. **Phases.** Address (still frames), takeaway, top (hands highest), delivery (hands back near hip height), impact (hands back at address height, checked against the strike sound), finish.
4. **Scale.** Distances are measured in torso lengths and converted to inches by assuming the shoulder-to-hip torso is 30% of the height entered in Setup. A wrong height scales every inch value.
5. **Plane lines.** Blue: ball through the hands at address. Pink dashed: ball through the shoulders. The ball is estimated (about a 56° shaft angle) unless set by hand.
6. **Metrics**, each compared with a target band.

## 2. Colours and score

- Green: inside the target band. Yellow: outside it but inside the wider band. Red: outside both.
- Each metric scores 100 in green, about 60 at the yellow edge, falling toward 0 beyond. The swing score is a weighted average.
- "Main fix" is the metric with the largest weighted shortfall. Drills come from that metric.

## 3. Targets and how well supported they are

Support: **Loosely sourced** means a published figure exists but it is a popular benchmark or a small sample. **Rule of thumb** means coaching convention with no published threshold that we found.

| Metric | Green band | Views | Support | Notes |
|---|---|---|---|---|
| Tempo (back : down) | 2.4 to 3.6 : 1 | dtl, face | Loosely sourced | “3 : 1” is a popular benchmark from a 2004 book. Independent measurements of tour players land between about 2.5 and 3.9 : 1 depending on the study, so the green band is deliberately wide. |
| Head movement | 0.0 to 3.0 in | dtl, face | Rule of thumb | One small motion-capture study found the best group moved the head about 0.8 in and weaker players about 4.6 in. Down the line this only measures movement toward / away from the ball, not sway toward the target. |
| Head rise at impact | -3.0 to 2.0 in | dtl, face | Rule of thumb | No published benchmark. Head tilt and camera perspective add about ±2 in of noise. |
| Shoulder turn (top) | 55 to 100° | dtl, face | Rule of thumb | Tuned on one real swing. The phone’s 3D estimate reads lower than the real turn, so the ranges are not tour numbers. |
| Hip turn (top) | 25 to 55° | dtl, face | Rule of thumb | Same as shoulder turn: the model’s reading, tuned on one swing. |
| X-factor (sh – hip) | 20 to 55° | dtl, face | Loosely sourced | TPI quotes about 45° as a tour average (dataset not published); a Stanford study measured a 56° peak during the downswing. The app reads lower than reality, so its band starts at 20°. |
| Lead-arm straightness (top) | 160 to 180° | dtl, face | Rule of thumb | Coaching rule of thumb: a long lead arm keeps the swing arc wide. |
| Trail-knee flex change | -12 to 10° | dtl, face | Rule of thumb | Coaching rule of thumb. |
| Spine-angle loss (address→impact) | -3 to 5° | dtl | Rule of thumb | Positive = standing up (the classic fault), negative = bending over more. No published degree threshold. |
| Hips toward ball (early extension) | -1.0 to 2.0 in | dtl | Rule of thumb | Positive = hips move toward the ball (early extension). Instruction sources describe the fault but give no inch threshold. |
| Hands vs plane (delivery) | -5.0 to 2.0 in | dtl | Rule of thumb | Positive = hands outside the address plane line (over the top). Sources agree out / over is a fault but not by how much. |
| Hip shift to target (impact) | 1.5 to 6.5 in | face | Rule of thumb | Coaching rule of thumb (face-on only). |
| Hip sway away (backswing) | 0.0 to 2.5 in | face | Rule of thumb | Coaching rule of thumb (face-on only). |
### Sources consulted (benchmarks are mixed and sample-dependent)

- Tempo: [MyGolfSpy on the 3:1 claim](https://mygolfspy.com/news-opinion/the-ideal-tempo-is-3-to-1-myth-or-fact-heres-what-tour-players-do/), [TPI video timing](https://www.mytpi.com/articles/biomechanics/measuring-the-timing-of-the-golf-swing-from-video), [arXiv: measuring tempo](https://arxiv.org/pdf/1001.1137).
- X-factor: [TPI](https://www.mytpi.com/articles/biomechanics/the-difference-between-x-factor-and-x-factor-stretch), [Stanford study](https://med.stanford.edu/news/all-news/2011/07/study-of-golf-swings-pinpoints-biomechanical-differences-between-pros-and-amateurs.html), [Cole 2009 review](https://acuresearchbank.acu.edu.au/download/ae6894a7993c13c80893a62be2568b2009d54d21d8f9710ac02ba831c6079456/1086494/Cole_2009_The_X_Factor_and_its_relationship_to.pdf).
- Head movement: [University of Konstanz motion-capture study](https://ojs.ub.uni-konstanz.de/cpa/article/view/1991/1859) (preliminary).
- Early extension (description only, no inch threshold): [Golf.com](https://golf.com/instruction/early-extension-killing-golf-swing-setup-play-smart/).

## 4. Known limits

- **One camera.** Turn angles and anything along the camera's line of sight are approximate. Down-the-line cannot see sway toward the target. Face-on cannot see plane or posture well.
- **Tempo** resolves to one frame (about ±33 ms at 30 fps, roughly ±0.3 on the ratio). Use 60 fps for better resolution.
- **No club tracking.** The plane comes from the hands and ball position.
- **Camera angle.** More than about 15° off the target line skews plane and turn numbers.
- **Calibration.** The turn ranges were tuned on a single real swing. The model has **not** yet been validated against tour-player swings.

## 5. How to validate and tune the model

The most useful test set is 10 to 20 clips of good players filmed the same way the app expects: down-the-line at hand height (and a face-on pair), 30 to 60 fps, whole body in frame, with a strike sound. Import each in **Tools ▸ Import**, then compare the metric spread with the target bands and move a band only when several independent good swings agree. Broadcast footage is usually the wrong angle, cut or slow-motion, so it makes a poor test set.
