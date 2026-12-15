# How it works

Parking slot occupancy from a fixed camera, with few labeled examples. The data is simulated.
GitHub renders the diagrams below. PNG copies are in `docs/figures/architecture-N.png`.

## 1. Overview

```mermaid
flowchart LR
    sim["Simulator<br/>render.py + scene yaml"] --> data["clip.mp4<br/>slots.json<br/>labels.csv"]
    data -->|"train clip,<br/>K labeled frames"| cal["Calibrate<br/>few-shot prototypes"]
    cal --> pf[("prototypes.npz")]
    data -->|"test clip"| live["Live loop<br/>classify every slot"]
    pf --> live
    live --> out["events: JSONL or MQTT<br/>annotated video"]
    out --> score["Score<br/>accuracy, flicker, latency"]
    data -. "labels.csv" .-> score
```

## 2. Calibrate (once per camera)

```mermaid
flowchart LR
    a["train clip + labels.csv + slots.json"] --> b["sample K frames<br/>uniform, diverse or change"]
    b --> c["crop each slot to 64x64"]
    c --> d["embed<br/>handcrafted or resnet18"]
    d --> e["prototypes<br/>mean embedding of empty and of occupied"]
    e --> f[("prototypes.npz<br/>+ ROI hash + image size")]
```

## 3. Live loop (file, webcam or stream)

```mermaid
flowchart LR
    pf[("prototypes.npz")] -. "start-up check:<br/>frame size and ROI hash" .-> src
    src["video source"] --> gate["FrameGate<br/>every N frames or on change"]
    gate --> crop["crop each slot"]
    crop --> emb["embed"]
    emb --> cls["cosine similarity<br/>to the two prototypes"]
    pf --> cls
    cls --> vote["majority vote<br/>last W processed frames"]
    vote --> flip{"state flipped?"}
    flip -->|yes| ev["event: slot, state, time"]
    ev --> pub["JSONL file or MQTT"]
    vote --> vid["annotated video"]
```

## 4. Few-shot classification of one slot

```mermaid
flowchart LR
    subgraph SUPPORT["Support set: K labeled frames"]
        e["crops labeled empty"] --> ee["embeddings"] --> pe(["prototype: empty"])
        o["crops labeled occupied"] --> oe["embeddings"] --> po(["prototype: occupied"])
    end
    q["new slot crop"] --> qe["embedding"]
    qe --> c{"cosine similarity<br/>closer to which prototype?"}
    pe --> c
    po --> c
    c --> r["empty or occupied"]
```

No gradient training happens. "Training" is averaging the embeddings of the K labeled frames. A class with no support example makes every query take the other class.

## 5. Car drive in and out (simulator, `lot_drive.yaml`)

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Empty
    Empty --> Arriving: car enters from left or right, drives the aisle, turns in
    Arriving --> Parked: reaches the slot centre
    Parked --> Leaving: car backs out to the aisle
    Leaving --> Empty: exits the lot
    note right of Arriving
        label: occupied once the car centre
        is inside the slot footprint
    end note
    note right of Parked
        label: occupied
    end note
    note right of Leaving
        label: occupied until the car centre
        leaves the footprint
    end note
```

Only one car moves at a time, so cars never collide. A car in the aisle occupies no slot.

## 6. Which script answers which question

```mermaid
flowchart LR
    sim["simulator<br/>train clip + test clip"] --> rp["run_prototype.py<br/>one frame per sample"]
    sim --> rv["run_video_prototype.py<br/>8-frame windows"]
    sim --> rs["replay_sim.py<br/>live loop on the test clip"]

    rp --> q1["Which frames to label?<br/>consecutive, uniform, random, diverse, change<br/>at 1, 2, 4, 8 labeled frames"]
    rv --> q2["Does a video model help?<br/>hc-frame, hc-mean, r18-frame, r18-mean, r3d18"]
    rs --> q3["Does live match offline?<br/>vote 1, 3, 5: accuracy, events, latency"]
    tests["pytest"] --> q4["Do the pieces behave?<br/>crops, samplers, windows, live, motion"]
```
