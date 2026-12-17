#!/usr/bin/env python3
"""Builds the static portfolio: index.html and one page per project in work/.

Edit the PROJECTS list (and the home page text further down), then run:
    python3 build_site.py
Everything is plain HTML afterwards, so GitHub Pages serves it as-is.
"""
import html
import os

SITE = "https://aselamviraj.github.io"
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@500;700;800&family=Red+Hat+Text:wght@400;500;600&display=swap" rel="stylesheet">')
LINKS = {
    "whatsapp": "https://wa.me/971541620095",
    "linkedin": "https://www.linkedin.com/in/asela-madhushanka",
    "github": "https://github.com/AselaMViraj",
    "upwork": "https://www.upwork.com/freelancers/~01abd0fc079d50eeee",
}
esc = html.escape


# --------------------------------------------------------------------------
# Projects. Media items: ("img"|"video", src, caption[, poster]) and an
# optional 4th flag "fail" marks a failure case.
# --------------------------------------------------------------------------
PROJECTS = [
    dict(
        slug="multi-camera-orin",
        title="Six synchronized high-speed cameras on one Jetson AGX Orin",
        card="Bring-up of a 6-camera global-shutter GMSL3 rig at up to 125 fps per camera, with hardware sync and a GPU cascade so detection keeps up.",
        tags=["Embedded vision", "Edge AI", "Hardware bring-up"],
        cover="img/cover-orin.svg", cover_alt="Diagram: six IMX900 cameras connected over GMSL3 to a Jetson AGX Orin",
        metrics=[("125 fps", "per camera, 8-bit, full resolution"), ("109 fps", "per camera, 10-bit"), ("6", "hardware-synchronized streams"), ("≈21 Gbps", "raw pixel data into one module at 10-bit")],
        spec=[("Compute", "NVIDIA Jetson AGX Orin, JetPack 6"), ("Cameras", "6 × Sony IMX900, 3.2 MP colour global shutter"),
              ("Link", "GMSL3 (12 Gbps) through an 8-channel deserializer board"), ("Modes", "8-bit 125 fps, 10-bit 109 fps, 12-bit 72 fps per camera"),
              ("Sync", "Hardware frame trigger shared by all cameras"), ("Inference", "YOLO11 with TensorRT, GPU cascade for small objects")],
        problem="""<p>A product needed six cameras looking at the same scene, all captured on the same frame tick, at frame rates high enough to follow fast small objects, and processed on one edge computer with no cloud. Off-the-shelf drivers didn't get there: the links came up slower than the hardware supports, and running a detector on six full-resolution streams at 100+ fps is far beyond what one Orin can do.</p>""",
        flow=[("6 × IMX900", "global shutter, 3.2 MP"), ("GMSL3 links", "12 Gbps each"), ("Deserializer", "8-channel, hardware trigger"), ("Capture + ISP", "GPU-accelerated"), ("Cascade", "GPU candidates → crop inference"), ("Results + recording", "tiered storage")],
        built="""<p><b>Driver work.</b> The vendor driver as shipped could not run the links at 12 Gbps on this board. I traced it to the link-rate sequence and fixed it: links first lock at 6 Gbps and are then upgraded, stale rate bits are cleared on every speed change, and a 6 Gbps code path that could never be reached now works. That was the difference between the 10-bit 109 fps mode working or not.</p>
<p><b>Sync and image processing.</b> All six cameras share one hardware trigger, so their frames line up in time, which multi-view geometry needs. Debayering and image tuning run on the GPU. I set up OpenCV 5 with CUDA, PyTorch and MC-Calib for multi-camera calibration on the device.</p>
<p><b>Making inference fit.</b> Benchmarks with YOLO11 and TensorRT showed that full-resolution inference on six streams at 109 fps is not feasible on one Orin. Instead, a GPU kernel finds candidate regions on downscaled frames and the detector only runs on small full-resolution crops. I've published a clean-room version of this idea as <a href="cuda-cascade-detector.html">CUDA cascade detector</a>.</p>
<p><b>Recording.</b> The Orin's hardware encoder can't compress six full-rate streams in H.265, so recording uses a tiered design: a local NVMe buffer, then site storage, then the cloud.</p>""",
        role=["Camera, link and sync architecture", "Kernel driver debugging and fixes for 12 Gbps GMSL3", "GPU image pipeline and calibration toolchain", "Inference benchmarking and the cascade design", "Setup guides and runbooks for the team"],
        data="""<p>Raw data rates are what drive the hardware choices here. At about 3.2 MP per frame, one camera produces roughly 3.2 Gbps at 8-bit 125 fps and 3.5 Gbps at 10-bit 109 fps. That's more than half of a 6 Gbps GMSL2 link, which is why GMSL3 at 12 Gbps matters. Six cameras at 10-bit add up to about 21 Gbps of raw pixels into one module.</p>""",
        bars=dict(title="Raw data per camera vs link capacity (Gbps, approximate)", rows=[("8-bit, 125 fps", 3.2, ""), ("10-bit, 109 fps", 3.5, ""), ("12-bit, 72 fps", 2.8, ""), ("GMSL2 link", 6, "line"), ("GMSL3 link", 12, "hot")], max=12, unit="Gbps"),
        limits="""<p>Full-resolution detection on every frame of every camera doesn't fit on one Orin, which is why the cascade exists. Small, still objects don't produce candidates in a motion-based first stage, so the system needs a slower full-frame pass as a fallback.</p>""",
        media=[],
        confidential="This system was built for a commercial product. What's shown here is the architecture, my engineering work and approximate hardware figures. No footage, client data, model weights or product details are included.",
        stack=["Jetson AGX Orin", "GMSL3", "Linux kernel drivers", "CUDA", "TensorRT", "YOLO11", "OpenCV 5", "MC-Calib"],
        links=[],
    ),
    dict(
        slug="cuda-yolo-preprocess",
        title="Fused CUDA kernels for YOLO preprocessing",
        card="Frame to YOLO tensor in one GPU pass: 0.049 ms per 1080p frame on Jetson AGX Orin, 3× faster than a naive GPU port. Open source.",
        tags=["GPU programming", "Open source"],
        cover="img/cover-cuda.svg", cover_alt="Bar chart of kernel time per 1080p frame for four kernel versions",
        metrics=[("0.049 ms", "per 1080p frame, FP16 output"), ("3.0×", "faster than the naive GPU port"), ("47–124×", "faster than single-threaded CPU"), ("3,275 fps", "end to end with upload, 2 streams")],
        spec=[("Hardware", "Jetson AGX Orin, 16 SMs, compute capability 8.7"), ("Toolkit", "CUDA 12.6, C++17, CMake"), ("Input", "BGR uint8 frames, 640×480 to 3840×2160"),
              ("Output", "640×640 RGB, NCHW, FP32 or FP16"), ("Timing", "CUDA events, 500 iterations after warm-up"), ("Registers", "34–38 per thread, full occupancy at 256 threads")],
        problem="""<p>Real-time detection pipelines often run the model on the GPU but still prepare frames on the CPU, or port the OpenCV chain to the GPU step by step: resize, pad, colour convert, normalise, transpose. Each step reads and writes the whole image again. At high frame rates and several cameras, that wasted memory traffic adds up.</p>""",
        flow=[("Camera frame", "BGR uint8, HWC"), ("One fused kernel", "letterbox + bilinear + BGR→RGB + /255 + HWC→CHW"), ("Network tensor", "NCHW, FP32 or FP16")],
        built="""<p>One thread per output pixel works out where that pixel comes from, samples the source bilinearly (OpenCV's half-pixel convention), and writes the final value straight into the tensor the engine reads. A warp covers 32 consecutive pixels, so every store into the R, G and B planes is fully coalesced. Padding pixels never touch the source.</p>
<p>I wrote four versions to compare: the naive multi-step port, the fused kernel, a version that caches per-column coefficients in shared memory and writes two pixels per thread, and an FP16-output version for FP16 TensorRT engines.</p>""",
        role=["Kernel design and implementation", "CPU reference and test suite", "Benchmark tool and Orin measurements", "Documentation"],
        data="""<p>The per-pixel math is shared by the CPU and GPU code, so correctness is checked tightly: 32 GPU test cases (portrait, 4K, odd sizes, batches, tiny images) match the CPU reference with zero error for the fused kernels. The CPU reference itself matches OpenCV's <code>resize</code> + <code>copyMakeBorder</code> within 1/255. The small difference comes from OpenCV's 11-bit fixed-point weights.</p>""",
        bars=dict(title="Kernel time per 1080p frame on Jetson AGX Orin (ms, lower is better)", rows=[("Naive, 4 steps", 0.148, ""), ("Fused", 0.099, ""), ("Fused + vec2", 0.075, ""), ("Fused, FP16 out", 0.049, "hot")], max=0.148, unit="ms"),
        limits="""<p>FP16 output is the fastest in every case, which shows the kernel is limited by memory bandwidth, not math. The vec2 optimisation gives no gain at 720p. End to end, the host-to-GPU copy costs far more than the kernel; two streams overlapping copy and compute only save about 11%. On Jetson, zero-copy buffers from the capture path remove the copy entirely.</p>""",
        media=[],
        confidential=None,
        stack=["CUDA", "C++17", "CMake", "Nsight", "TensorRT-ready"],
        links=[("View the code on GitHub", "https://github.com/AselaMViraj/cuda-yolo-preprocess")],
    ),
    dict(
        slug="cuda-cascade-detector",
        title="Two-stage CUDA cascade for small, fast objects",
        card="GPU kernels find where something moved, and the detector only looks at full-resolution crops of those places. Bit-exact against a CPU reference.",
        tags=["GPU programming", "Small-object detection", "Open source"],
        cover="img/cover-cascade.svg", cover_alt="Motion heat map with a few candidate regions cut out as crops for the detector",
        metrics=[("≤131 k", "pixels per frame sent to the network, vs 1,638 k at 1280"), ("12 px", "ball size kept at native resolution"), ("100%", "of synthetic test frames: ball inside a crop"), ("Bit-exact", "GPU vs CPU reference")],
        spec=[("Stage 1", "Luma block sums + 3-frame difference, then local maxima"), ("Stage 2", "Top-K bilinear crops into a [K, 3, N, N] batch"),
              ("Stage 3", "Any detector; demo uses YOLO via PyTorch"), ("Hand-off", "Crops written straight into a torch.cuda tensor"),
              ("Targets", "sm_75 / 86 / 87 / 89"), ("Tests", "CPU properties + GPU vs CPU frame by frame")],
        problem="""<p>A 12-pixel ball in a 1080p frame shrinks to about 4 pixels when the frame is letterboxed to a 640×640 detector input. That's too small to detect reliably. Running the detector at 1280 costs four times as much, and tiling costs even more. But in a static camera most of the frame doesn't change, so most of that compute is wasted.</p>""",
        flow=[("Frame", "full resolution"), ("Luma + motion", "s×s blocks, 3-frame difference"), ("Local maxima", "shared-memory tile, atomic append"), ("Top-K crops", "one batched launch"), ("Detector", "only on crops")],
        built="""<p>The first kernel reads each block of the frame once and writes only a small luma map and a motion score. Three-frame differencing keeps the object's current position and rejects the "ghost" at its old one. The second kernel loads a tile plus halo into shared memory, keeps cells that no neighbour beats, and appends them with a single <code>atomicAdd</code>. The host picks the top K, skipping overlapping ones, and the third kernel writes the normalised crops straight into the detector's input tensor.</p>
<p>Stage 1 uses integer math only, so the GPU result equals the CPU reference bit for bit, and the tests check exactly that.</p>""",
        role=["Algorithm and kernel design", "CPU reference and synthetic test generator", "C API and Python/YOLO demo"],
        data="""<p>There's no public footage involved: a synthetic generator renders a textured background, sensor noise, light flicker, a large slow distractor and a fast 12 px ball with known ground truth. On that sequence the ball was inside one of the top-32 crops in every frame tested (38/38 at 720p and at 1080p), with about 6 and 13 raw candidates per frame.</p>""",
        bars=dict(title="Pixels the detector processes per frame (thousands)", rows=[("Full frame at 1280", 1638, ""), ("Full frame at 640", 410, ""), ("Cascade, 32 crops of 64×64", 131, "hot")], max=1638, unit="k px"),
        limits="""<p>It only works for static cameras: camera motion makes the whole frame "move". Objects at rest produce no motion signal, so real systems add a slower full-frame pass or tracking. Stage 1 also fires on players, shadows and light changes, which is why the crops go to a detector instead of being trusted directly. Jetson timings will be added after the Orin benchmark run.</p>""",
        media=[],
        confidential=None,
        stack=["CUDA", "C++17", "Python", "PyTorch", "YOLO", "ctypes"],
        links=[("View the code on GitHub", "https://github.com/AselaMViraj/cuda-cascade-detector")],
    ),
    dict(
        slug="stitch-inspection",
        title="Real-time stitch and seam defect inspection",
        card="Live inspection of stitched seams: every stitch found, its distance to the fabric edge measured in millimetres, and out-of-tolerance regions flagged.",
        tags=["Manufacturing QC", "Computer vision"],
        cover="img/stitch-fail.jpg", cover_alt="Seam flagged red: stitch-to-edge distance 7.37 mm, outside the 5.0 to 7.0 mm tolerance",
        metrics=[("~36 fps", "live overlay on the inspection camera"), ("5.0–7.0 mm", "tolerance checked per region"), ("Every stitch", "detected and measured")],
        spec=[("Camera", "Microscope endoscope camera over the seam"), ("Compute", "Mac Mini M4 (Apple GPU via MPS / CoreML)"), ("Model", "YOLOv8s segmentation"),
              ("Classes", "Stitches, fabric edge and three defect classes"), ("Output", "Live overlay + per-region results sent to a QC server")],
        problem="""<p>Stitch-to-edge distance decides whether a seam passes quality control, and checking it by eye is slow and inconsistent. The line needed a system that checks every seam as it passes the camera and logs the result.</p>""",
        flow=[("Camera", "close-up of the seam"), ("YOLO segmentation", "stitches + fabric edge"), ("Perspective correction", "pixels → millimetres"), ("Tolerance check", "per region"), ("Overlay + server", "QC logging")],
        built="""<p>A YOLO segmentation model finds each stitch and the fabric edge. After perspective correction, pixel distances become millimetres, and each region of the seam is checked against the 5.0–7.0 mm tolerance. The overlay shows stitch counts per region and the measured distance, and out-of-range regions turn red. Results are sent to a server over a socket for QC logging.</p>""",
        role=["Data collection and labelling", "Model training", "Camera calibration and pixel-to-mm mapping", "Measurement logic", "Live overlay and server reporting"],
        data="""<p>The dataset was built and labelled in Roboflow. The hard parts were class imbalance (good stitches vastly outnumber defects), very small defects relative to the frame, and keeping annotations consistent between labelling sessions.</p>""",
        bars=None,
        limits="""<p>Very small defects and rare defect classes are the weakest point, a direct result of the class imbalance above. Measurement accuracy depends on the calibration staying valid, so the camera mount must not move after calibration.</p>""",
        media=[("video", "media/stitch/live.mp4", "Live inspection on the line, about 36 fps", "media/stitch/live.jpg")],
        compare=[("img/stitch-pass.jpg", "Pass: average stitch-to-edge distance 5.71 mm, inside 5.0–7.0 mm"), ("img/stitch-fail.jpg", "Fail: 7.37 mm, both regions flagged out of range")],
        confidential=None,
        stack=["YOLOv8 segmentation", "PyTorch (MPS)", "CoreML", "OpenCV", "Roboflow", "Socket reporting"],
        links=[],
    ),
    dict(
        slug="fall-detection",
        title="Real-time fall detection, pose and distance estimation",
        card="Detects falls and posture in real time, recognises objects, and estimates how far people are from them with a single camera.",
        tags=["Safety and monitoring", "Computer vision"],
        cover="img/fall-pose.jpg", cover_alt="Pose skeleton on a person with fall status and pose label",
        metrics=[("~22 fps", "pose and fall detection"), ("4 poses", "sleeping, sitting, standing, walking"), ("1 camera", "for distance estimation")],
        spec=[("Compute", "CUDA GPU (PC)"), ("Models", "YOLOv8, MediaPipe Pose, Depth-Anything-V2"), ("Throughput", "~22 fps pose/fall, ~4.6 fps with depth"),
              ("Storage", "SQLite event log"), ("Interface", "Control GUI, multi-threaded processing")],
        problem="""<p>Fall monitoring has to work in real time and without wearables. Knowing how far a person is from furniture or equipment adds context, but stereo cameras or LiDAR add cost and setup.</p>""",
        flow=[("Camera", "single RGB"), ("YOLOv8", "people + objects"), ("MediaPipe Pose", "posture, fall logic"), ("Depth-Anything-V2", "monocular depth"), ("Events", "SQLite + GUI")],
        built="""<p>YOLOv8 finds people and objects, MediaPipe Pose classifies posture and drives the fall logic, and the Depth-Anything-V2 transformer estimates depth from the same single camera, so the system can report approximate distances between people and objects. Processing is multi-threaded, events are logged to SQLite, and a GUI controls the cameras and settings.</p>""",
        role=["System design", "Model integration and CUDA acceleration", "Fall and pose logic", "GUI and event logging"],
        data="""<p>Pose and fall detection run at about 22 fps. Adding monocular depth drops the depth view to about 4.6 fps, so depth runs as a separate, slower path instead of on every frame.</p>""",
        bars=dict(title="Throughput by pipeline (fps, higher is better)", rows=[("Pose + fall detection", 22, "hot"), ("With monocular depth", 4.6, "")], max=22, unit="fps"),
        limits="""<p>Monocular depth gives estimated, not measured, distances, so they're useful for context but not for precise measurement. The depth transformer is the bottleneck at about 4.6 fps.</p>""",
        media=[("img", "media/fall/distance.jpg", "Objects with estimated distances from a single camera, about 4.6 fps with the depth model", None)],
        confidential="Bystanders' faces are blurred.",
        stack=["YOLOv8", "MediaPipe", "Depth-Anything-V2", "CUDA", "SQLite", "Python"],
        links=[],
    ),
    dict(
        slug="tshirt-unfolding",
        title="Vision for robotic T-shirt unfolding",
        card="Finds the neck and sleeves of a crumpled T-shirt, turns them into 3D grasp points with stereo depth, and checks the result after each move.",
        tags=["Robotics", "Computer vision"],
        cover="img/tshirt.jpg", cover_alt="Crumpled navy T-shirt with the neck detected at 0.86 confidence",
        metrics=[("3D", "grasp points from ZED stereo depth"), ("Front / back", "and orientation from feature matching")],
        spec=[("Camera", "ZED stereo camera"), ("Detection", "YOLOv8: t-shirt, neck, sleeves"), ("Matching", "LightGlue feature matching"),
              ("Verification", "Segmentation and template matching")],
        problem="""<p>A crumpled garment has no fixed shape, so a robot can't use a fixed grasp. It needs to find meaningful parts like the neck and sleeves in whatever pose the shirt landed, know where they are in 3D, and confirm each step worked.</p>""",
        flow=[("ZED stereo", "image + depth"), ("YOLOv8", "neck, sleeves"), ("3D grasp points", "from depth"), ("LightGlue", "orientation, front/back"), ("Strategy + check", "segmentation, templates")],
        built="""<p>YOLOv8 detects the shirt and its parts. The ZED camera's depth turns each detection into a 3D grasp point for the robot. LightGlue feature matching works out orientation and whether the front or back is facing up. The system picks an unfolding strategy and, after each move, checks the result with segmentation and template matching.</p>""",
        role=["Dataset and detection model", "3D grasp point extraction", "Orientation and front/back logic", "Result verification"],
        data="""<p>Detections stay confident on dark fabric with clear folds (neck at 0.86). Light fabric on a dark background with a folded-over sleeve is harder: the sleeve is found at 0.64.</p>""",
        bars=None,
        limits="""<p>Confidence drops on light, low-texture fabric and when parts are folded under the shirt, which is when the verification step matters most.</p>""",
        media=[("video", "media/tshirt/detection.mp4", "Part detection on different shirts", "media/tshirt/detection.jpg")],
        compare=[("img/tshirt.jpg", "Clear case: neck at 0.86 on dark fabric"), ("media/tshirt/white-sleeve.jpg", "Harder case: folded sleeve on white fabric at 0.64")],
        confidential=None,
        stack=["YOLOv8", "ZED SDK", "LightGlue", "OpenCV", "Python"],
        links=[],
    ),
    dict(
        slug="dental-3d",
        title="3D dental surface segmentation and tartar analysis",
        card="A research tool that separates teeth from gums in 3D scans, splits tooth surfaces, and compares scans over time.",
        tags=["3D vision", "Research prototype"],
        cover="img/dental.jpg", cover_alt="3D dental scan: original model, teeth and gum segmentation, and marked tooth surfaces",
        metrics=[("3 steps", "teeth/gum, surfaces, region marking"), ("Before / after", "scan comparison")],
        spec=[("Input", "Large PLY point clouds from dental scans"), ("Rendering", "GPU-accelerated OpenGL, real-time 3D views"), ("Speed-ups", "Spatial indexing for large models"),
              ("Interface", "PyQt5 desktop app, data export")],
        problem="""<p>Comparing dental scans over time by eye is subjective. A tool that separates teeth from gums, splits tooth surfaces and lines up scans from different visits makes changes in tartar visible and measurable.</p>""",
        flow=[("PLY scan", "point cloud"), ("Teeth / gum", "segmentation"), ("Surface split", "inner and outer"), ("Region marking", "interactive"), ("Compare + export", "before vs after")],
        built="""<p>The tool loads large PLY point clouds, separates teeth from gums, splits inner and outer tooth surfaces, and lets the user mark regions interactively. Two scans can be compared to show where tartar has changed. Spatial indexing keeps large models responsive, and views render in real time with GPU-accelerated OpenGL.</p>""",
        role=["Segmentation pipeline", "3D viewer and interaction", "Scan comparison", "Desktop application"],
        data=None, bars=None,
        limits="""<p>This is a research prototype, not a clinically validated tool.</p>""",
        media=[], confidential=None,
        stack=["Point clouds", "OpenGL", "PyQt5", "NumPy", "Python"],
        links=[],
    ),
    dict(
        slug="lane-tracking",
        title="Lane detection and object tracking with classic OpenCV",
        card="Two fast, model-free pipelines, shown with their failure cases: lane lines from edges and Hough transforms, and single-object tracking with KCF.",
        tags=["Classic computer vision"],
        cover="media/lane/lane-1.jpg", cover_alt="Lane markings highlighted in green inside the region of interest",
        metrics=[("0", "neural networks needed"), ("Real time", "on a CPU")],
        spec=[("Lane pipeline", "Region of interest → edges → Hough line segments"), ("Tracker", "OpenCV KCF, user picks the target once"), ("Compute", "CPU only")],
        problem="""<p>Not every problem needs a neural network. For lane markings on a clear highway and for following one selected vehicle, classic computer vision is fast, explainable and runs on a CPU.</p>""",
        flow=[("Dashcam frame", ""), ("Region of interest", "road ahead"), ("Edge detection", ""), ("Hough lines", "lane segments"), ("Overlay", "")],
        built="""<p>Lane detection limits the search to the road in front of the car, finds edges, and fits line segments to the markings frame by frame. The tracker lets the user select a vehicle once and follows it with OpenCV's KCF tracker, showing progress and tracking status live.</p>""",
        role=["Both pipelines, end to end"],
        data=None, bars=None,
        limits="""<p>The failure cases shown above are the honest reason most production systems use learned models: worn or dashed markings and curves break straight-line fitting, and one marking can produce several duplicate segments.</p>""",
        media=[("video", "media/tracking/kcf.mp4", "KCF tracker following a selected car", "media/tracking/kcf.jpg"),
               ("img", "media/lane/lane-2.jpg", "Failure case: one marking produces several duplicate segments", None, "fail"),
               ("img", "media/lane/lane-3.jpg", "Failure case: dashed centre lines are missed and the curve is only partly found", None, "fail")],
        confidential=None,
        stack=["OpenCV", "Canny edges", "Hough transform", "KCF tracking", "Python"],
        links=[],
    ),
]


# --------------------------------------------------------------------------
# Shared parts
# --------------------------------------------------------------------------
def head(title, desc, root, path, og_image="img/og.jpg"):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="claude:search" content="Portfolio website for an edge AI and computer vision engineer, with detailed pages for camera, GPU and detection projects, services and a contact form. Near-black pages with a magenta accent, detection frames, pipeline diagrams, spec sheets and benchmark bars. Also known as an engineering portfolio, project showcase or freelancer landing page.">
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/{path}">
<meta property="og:image" content="{SITE}/{og_image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='12' fill='%23e0115f'/%3E%3C/svg%3E">
{FONTS}
<link rel="stylesheet" href="{root}css/site.css">
</head>
<body>
<header><div class="wrap">
  <a class="logo" href="{root}index.html"><i></i>Asela Madhushanka</a>
  <nav aria-label="Main"><a href="{root}index.html#work">Work</a><a href="{root}index.html#services">Services</a><a href="{root}index.html#about">About</a><a href="{root}index.html#faq">FAQ</a></nav>
  <a class="btn hot" href="{root}index.html#contact">Start a project</a>
</div></header>
"""


def foot(root):
    return f"""<footer><div class="wrap">
  <span>© 2026 Asela Madhushanka · Edge AI and computer vision engineering · Dubai, UAE</span>
  <nav><a href="{LINKS['linkedin']}">LinkedIn</a><a href="{LINKS['github']}">GitHub</a><a href="{LINKS['whatsapp']}">WhatsApp</a><a href="{root}index.html#contact">Contact</a></nav>
</div></footer>
<script src="{root}js/site.js"></script>
</body>
</html>
"""


def chips(items):
    return '<ul class="chips">' + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def nums(metrics):
    return '<div class="nums">' + "".join(f"<span><b>{esc(v)}</b>{esc(l)}</span>" for v, l in metrics) + "</div>"


def slide(item, root):
    kind, src, cap = item[0], item[1], item[2]
    poster = item[3] if len(item) > 3 else None
    fail = len(item) > 4 and item[4] == "fail"
    label = "Failure case" if fail else ("Video" if kind == "video" else "")
    badge = f'<span class="kind">{label}</span>' if label else ""
    if kind == "video":
        p = f' poster="{root}{poster}"' if poster else ""
        el = f'<video src="{root}{src}"{p} controls muted playsinline preload="metadata"></video>'
    else:
        el = f'<img src="{root}{src}" alt="{esc(cap)}" loading="lazy">'
    return f'<figure class="slide{" fail" if fail else ""}">{el}{badge}<figcaption>{esc(cap)}</figcaption></figure>'


def gallery(items, root, label):
    return f'<div class="media" aria-label="{esc(label)}"><div class="track">' + "".join(slide(i, root) for i in items) + "</div></div>"


def barchart(b):
    rows = []
    for name, v, kind in b["rows"]:
        w = max(2, round(v / b["max"] * 100))
        val = f"{v:g} {b['unit']}" if b["unit"] not in ("ms",) else f"{v:.3f} ms"
        rows.append(f'<div class="bar {kind}"><span>{esc(name)}</span><i><em style="width:{w}%"></em></i><b>{esc(val)}</b></div>')
    return f'<figure class="bars"><figcaption>{esc(b["title"])}</figcaption>{"".join(rows)}</figure>'


# --------------------------------------------------------------------------
# Project page
# --------------------------------------------------------------------------
CASE_CSS = """<style>
.case-top{padding:clamp(36px,6vw,72px) 0 clamp(28px,4vw,48px);background:var(--band);border-bottom:1px solid var(--line)}
.back{display:inline-block;color:var(--soft);text-decoration:none;margin-bottom:22px}.back:hover{color:#fff}
.case-top h1{font-size:clamp(34px,4.6vw,56px);max-width:18em;margin:14px 0 18px}
.case-top .lead{color:var(--soft);font-size:clamp(17px,1.6vw,20px);max-width:40em;margin-bottom:30px}
.hero-media{margin-top:clamp(28px,4vw,44px)}
.hero-media .slide{aspect-ratio:16/9}
.hero-media img.cover{width:100%;border-radius:14px;border:1px solid var(--line);aspect-ratio:16/9;object-fit:cover;background:#000}
.grid{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,4fr);gap:clamp(28px,5vw,72px);align-items:start}
.body h2{font-size:clamp(24px,2.6vw,32px);margin:clamp(36px,5vw,56px) 0 16px}.body h2:first-child{margin-top:0}
.body p{color:#d3daea;max-width:42em}.body p b{color:#fff}.body a{color:var(--hot2)}
.body code{background:var(--panel);padding:1px 6px;border-radius:5px;font-size:.92em}
.side{position:sticky;top:96px;display:grid;gap:20px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:22px}
.card h3{font-size:18px;margin-bottom:12px}
.spec{margin:0;display:grid;gap:12px}.spec div{display:grid;gap:2px}.spec dt{font-size:13px;color:var(--soft)}.spec dd{margin:0;font-weight:600;font-size:15px}
.role{margin:0;padding-left:18px;color:#d3daea;font-size:15px}.role li{margin-bottom:6px}
.flow{list-style:none;padding:0;margin:8px 0 8px;display:flex;flex-wrap:wrap;gap:10px 0;align-items:stretch}
.flow li{display:flex;align-items:center}
.flow li:not(:last-child)::after{content:"→";color:var(--hot2);font-weight:800;padding:0 8px}
.flow div{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;font-size:14px;color:var(--soft);max-width:12em}
.flow div b{display:block;color:#fff;font-size:15px}
.flow li:nth-child(3) div,.flow li:last-child div{border-color:#5a2140}
.bars{margin:18px 0 8px;display:grid;gap:10px}
.bars figcaption{font-size:14px;color:var(--soft);margin-bottom:4px}
.bar{display:grid;grid-template-columns:minmax(0,11em) minmax(0,1fr) 6.5em;align-items:center;gap:12px;font-size:14px;color:var(--soft)}
.bar i{display:block;height:14px;border-radius:7px;background:#121d3a}.bar em{display:block;height:100%;border-radius:7px;background:#4a5d94}
.bar.hot em{background:var(--hot)}.bar.line em{background:#7a86a8}.bar b{color:#fff;text-align:right}
@media(max-width:560px){.bar{grid-template-columns:minmax(0,1fr) 6em}.bar i{grid-column:1/-1;grid-row:2}}
.compare{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;margin:14px 0}
.compare figure{margin:0}.compare img{width:100%;border-radius:10px;border:1px solid var(--line);aspect-ratio:4/3;object-fit:cover;background:#000}
.compare figcaption{font-size:14px;color:var(--soft);margin-top:8px}
@media(max-width:560px){.compare{grid-template-columns:minmax(0,1fr)}}
.note{border-left:4px solid var(--hot);background:var(--panel);padding:14px 18px;border-radius:0 10px 10px 0;color:#d3daea;font-size:15px;margin:24px 0}
.note b{color:#fff}
.links{display:flex;flex-wrap:wrap;gap:10px}
.next{border-top:1px solid var(--line);margin-top:clamp(48px,7vw,88px);padding-top:32px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:18px}
.next a.nx{text-decoration:none}.next small{display:block;color:var(--soft)}.next strong{font:700 clamp(19px,2vw,24px) "Red Hat Display",sans-serif}
.next a.nx:hover strong{color:var(--hot2)}
@media(max-width:900px){.grid{grid-template-columns:minmax(0,1fr)}.side{position:static}}
</style>"""


def case_page(p, i):
    root = "../"
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    # Hero: first video/image in media, else the cover.
    hero_items = [m for m in p["media"] if m[0] == "video"][:1]
    if hero_items:
        hero = gallery(hero_items, root, p["title"])
        rest = [m for m in p["media"] if m not in hero_items]
    else:
        hero = f'<img class="cover" src="{root}{p["cover"]}" alt="{esc(p["cover_alt"])}">'
        rest = p["media"]

    body = [f'<h2>The problem</h2>{p["problem"]}',
            '<h2>How it works</h2><ol class="flow">' + "".join(f'<li><div><b>{esc(a)}</b>{esc(b)}</div></li>' for a, b in p["flow"]) + "</ol>",
            p["built"]]
    if p.get("compare"):
        body.append('<div class="compare">' + "".join(
            f'<figure><img src="{root}{src}" alt="{esc(cap)}" loading="lazy"><figcaption>{esc(cap)}</figcaption></figure>' for src, cap in p["compare"]) + "</div>")
    if p.get("data") or p.get("bars"):
        body.append("<h2>Data, evaluation and numbers</h2>" + (p.get("data") or "") + (barchart(p["bars"]) if p.get("bars") else ""))
    if rest:
        body.append("<h2>Media</h2>" + gallery(rest, root, "More images and videos"))
    body.append(f'<h2>Where it struggles</h2>{p["limits"]}')
    if p.get("confidential"):
        body.append(f'<p class="note"><b>Confidentiality.</b> {esc(p["confidential"])}</p>')
    if p["links"]:
        body.append('<div class="links">' + "".join(f'<a class="btn hot" href="{u}">{esc(t)}</a>' for t, u in p["links"]) + "</div>")

    spec = '<dl class="spec">' + "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in p["spec"]) + "</dl>"
    side = (f'<div class="card"><h3>Hardware and runtime</h3>{spec}</div>'
            f'<div class="card"><h3>My role</h3><ul class="role">' + "".join(f"<li>{esc(r)}</li>" for r in p["role"]) + "</ul></div>"
            f'<div class="card"><h3>Stack</h3>{chips(p["stack"])}</div>')

    return (head(f'{p["title"]} · Asela Madhushanka', p["card"], root, f'work/{p["slug"]}.html',
                 og_image=p["cover"] if p["cover"].endswith(".jpg") else "img/og.jpg")
            + CASE_CSS + f"""
<main>
<section class="case-top"><div class="wrap">
  <a class="back" href="{root}index.html#work">← All projects</a>
  <div class="tags">{"".join(f"<span>{esc(t)}</span>" for t in p["tags"])}</div>
  <h1>{esc(p["title"])}</h1>
  <p class="lead">{esc(p["card"])}</p>
  {nums(p["metrics"])}
  <div class="hero-media">{hero}</div>
</div></section>
<section class="sec"><div class="wrap">
  <div class="grid">
    <div class="body">{"".join(body)}</div>
    <aside class="side">{side}</aside>
  </div>
  <div class="next">
    <a class="nx" href="{nxt["slug"]}.html"><small>Next project</small><strong>{esc(nxt["title"])} →</strong></a>
    <a class="btn hot" href="{root}index.html#contact">Discuss a similar project</a>
  </div>
</div></section>
</main>
""" + foot(root))


# --------------------------------------------------------------------------
# Home page
# --------------------------------------------------------------------------
def home():
    root = ""
    wall = [("img/stitch-live.jpg", "Seam inspection, live", "Live stitch detection overlay counting stitches per region"),
            ("img/fall-pose.jpg", "Fall and pose detection", "Pose skeleton on a person with fall status"),
            ("img/tshirt.jpg", "Garment part detection", "Neck of a crumpled T-shirt detected"),
            ("img/stitch-fail.jpg", "Out of tolerance: 7.37 mm", "Stitch-to-edge distance flagged red"),
            ("img/dental.jpg", "3D dental segmentation", "Dental scan segmented into teeth, gum and regions"),
            ("media/lane/lane-1.jpg", "Lane detection, classic CV", "Lane markings highlighted in green")]
    caps = [
        ("Computer vision and ML", "Detection, segmentation, pose and tracking models trained on your data and measured honestly.",
         ["Dataset design and labelling", "YOLO detection and segmentation", "Pose, tracking and 3D vision", "Measurement in real units"]),
        ("GPU and edge performance", "Making models fast enough for real time on the hardware you can actually deploy.",
         ["Custom CUDA kernels", "TensorRT and FP16 deployment", "Jetson Orin optimisation", "Profiling and benchmarks"]),
        ("Cameras and embedded hardware", "The part most AI teams avoid: sensors, links, drivers and synchronized capture.",
         ["Camera, lens and sensor selection", "GMSL and MIPI bring-up", "Multi-camera hardware sync", "Electronics and PCB design"]),
    ]
    services = [
        ("For quick answers", "Consultation", "30 or 60 minute calls to get unstuck or choose the right path before you spend money on hardware.",
         ["Camera, lens and sensor selection", "Jetson vs PC vs cloud for your model", "Slow YOLO or OpenCV pipelines", "Camera driver and integration issues", "Written summary and next steps"],
         ("Book a call", "book"), True),
        ("For complete systems", "End-to-end builds", "From idea to a working system on your hardware, documented so your team can run it.",
         ["Camera and compute selection", "Multi-camera capture and sync", "Model training and optimisation", "TensorRT deployment on Jetson", "Integration and testing"],
         ("Request a quote", ""), False),
        ("For training data", "Dataset creation", "Training-ready datasets for detection and segmentation, built by someone who trains the models.",
         ["Image and video capture plans", "Boxes, polygons and keypoints", "Quality checks on every batch", "YOLO, COCO or your format"],
         ("Request a quote", ""), False),
    ]
    steps = [("Consult", "We go through your goal, constraints and budget. You get a written recommendation and an estimate."),
             ("Prototype", "A working proof on real hardware and real data, so you see the accuracy and speed to expect."),
             ("Deploy", "Optimised, tested and documented on your target device, ready for your team to run.")]
    ways = [("You own what I build", "Code, models and documentation are yours at handover."),
            ("Tested on real hardware", "Every result is measured on the target device, with the numbers written down."),
            ("Confidential by default", "Happy to sign an NDA before you share data. Nothing from your project goes in my portfolio without permission.")]
    faq = [("Do you work with clients outside the UAE?", "Yes. I'm based in Dubai (GMT+4) and work remotely with clients anywhere, with calls at times that suit both sides."),
           ("Do I need to buy hardware first?", "No. It's usually better to talk first: picking the wrong camera or compute is the most expensive mistake in a vision project."),
           ("Can you sign an NDA?", "Yes, before you share any data or details."),
           ("What do you need for an estimate?", "Your goal, a few sample images or a short video, the hardware you have or are considering, and your timeline.")]
    cv = [("Multi-camera edge AI systems", "2026", "Jetson AGX Orin, GMSL3 cameras, real-time detection, Dubai"),
          ("Electronics Design Lead", "2025–2026", "EIX Consulting, Abu Dhabi"),
          ("Engineering Manager, then Computer Vision Engineer", "2023–2025", "Idea8, Sri Lanka"),
          ("BSc (Hons) Electrical and Electronic Engineering", "2023", "University of Jaffna")]
    tools = ["Python", "C++", "CUDA", "PyTorch", "TensorRT", "OpenCV", "YOLO", "NVIDIA Jetson", "GMSL / MIPI cameras", "Embedded Linux", "PCB design", "MQTT and AWS IoT", "PLC and SCADA"]

    cards = "".join(f"""<a class="cs" href="work/{p['slug']}.html">
  <img src="{p['cover']}" alt="{esc(p['cover_alt'])}" loading="lazy">
  <div><div class="tags">{"".join(f"<span>{esc(t)}</span>" for t in p['tags'])}</div>
  <h3>{esc(p['title'])}</h3><p>{esc(p['card'])}</p><span class="go">View project →</span></div>
</a>""" for p in PROJECTS)

    return head("Asela Madhushanka · Edge AI and computer vision engineer",
                "Real-time computer vision that runs on the edge: cameras, Jetson deployment, CUDA optimisation, model training and datasets. Based in Dubai.",
                root, "") + f"""
<style>
.hero{{padding:clamp(28px,5vw,64px) 0 clamp(56px,8vw,104px);background:radial-gradient(1200px 500px at 80% 0%,#1a1440 0%,transparent 60%),var(--bg)}}
.hero .wrap{{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:clamp(28px,4vw,56px);align-items:center}}
.me{{display:flex;align-items:center;gap:14px;margin-bottom:24px}}
.me img{{width:64px;height:64px;border-radius:50%;object-fit:cover;border:3px solid var(--hot)}}
.me b{{display:block}}.me span{{color:var(--soft);font-size:15px}}
.hero .lead{{font-size:clamp(17px,1.6vw,20px);color:var(--soft);max-width:34em;margin:22px 0 30px}}
.ctas{{display:flex;flex-wrap:wrap;gap:12px}}
.wall{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;padding:8px;background:#000;border-radius:16px;border:1px solid var(--line);box-shadow:0 40px 80px -40px rgba(224,17,95,.45)}}
.wall figure{{margin:0;position:relative;aspect-ratio:4/3;overflow:hidden;border-radius:8px;background:#0b1226}}
.wall img{{width:100%;height:100%;object-fit:cover}}
.wall figcaption{{position:absolute;left:6px;bottom:6px;background:rgba(0,0,0,.78);color:#fff;font-size:13px;padding:3px 8px;border-radius:4px}}
.wall figure:first-child::after{{content:"";position:absolute;top:8px;right:8px;width:9px;height:9px;border-radius:50%;background:var(--hot);animation:rec 1.6s steps(2) infinite}}
@keyframes rec{{50%{{opacity:0}}}}
.steps-strip{{display:flex;flex-wrap:wrap;gap:8px;margin-top:30px;padding:0;list-style:none}}
.steps-strip li{{font-size:14px;color:var(--soft);padding:6px 12px;border:1px solid var(--line);border-radius:999px}}
.steps-strip li b{{color:#fff}}
@media(max-width:900px){{.hero .wrap{{grid-template-columns:minmax(0,1fr)}}}}
@media(max-width:480px){{.wall{{grid-template-columns:repeat(2,minmax(0,1fr))}}.wall figure:nth-child(n+5){{display:none}}}}
.caps{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}}
.cap{{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:clamp(22px,3vw,32px)}}
.cap h3{{margin-bottom:10px}}.cap p{{color:var(--soft)}}.cap ul{{margin:0;padding-left:18px;color:#d3daea}}.cap li{{margin-bottom:6px}}
@media(max-width:900px){{.caps{{grid-template-columns:minmax(0,1fr)}}}}
.cases{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}}
.cs{{display:flex;flex-direction:column;text-decoration:none;background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden;transition:border-color .2s,transform .2s}}
.cs:hover{{border-color:var(--hot);transform:translateY(-3px)}}
.cs img{{width:100%;aspect-ratio:16/10;object-fit:cover;background:#000;border-bottom:1px solid var(--line)}}
.cs>div{{padding:22px 24px 26px;display:flex;flex-direction:column;gap:10px;flex:1}}
.cs p{{color:var(--soft);margin:0}}.cs .go{{color:var(--hot2);font-weight:600;margin-top:auto}}
@media(max-width:820px){{.cases{{grid-template-columns:minmax(0,1fr)}}}}
.svcs{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}}
.svc{{background:var(--panel);border-radius:16px;padding:clamp(22px,3vw,32px);display:flex;flex-direction:column;border:1px solid var(--line)}}
.svc.main{{background:linear-gradient(160deg,#3a0b25,#150a26);border-color:#5a2140}}
.svc .who{{font-size:15px;font-weight:600;color:var(--hot2);margin-bottom:8px}}.svc h3{{margin-bottom:12px}}
.svc p{{color:var(--soft)}}.svc ul{{margin:0 0 22px;padding-left:20px;color:#d3daea}}.svc li{{margin-bottom:6px}}
.svc .btn{{margin-top:auto;align-self:flex-start}}
@media(max-width:900px){{.svcs{{grid-template-columns:minmax(0,1fr)}}}}
.steps{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(20px,3vw,40px);list-style:none;padding:0;margin:0;counter-reset:s}}
.steps li{{counter-increment:s;border-top:4px solid var(--hot);padding-top:18px}}
.steps li::before{{content:"Step " counter(s);display:block;color:var(--hot2);font-weight:600;font-size:15px;margin-bottom:6px}}
.steps h3{{margin-bottom:8px}}.steps p{{color:var(--soft);margin:0}}
.ways{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:clamp(40px,6vw,64px)}}
.ways div{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:22px}}.ways h3{{font-size:20px;margin-bottom:8px}}.ways p{{color:var(--soft);margin:0}}
@media(max-width:820px){{.steps,.ways{{grid-template-columns:minmax(0,1fr)}}}}
.about .wrap{{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:clamp(28px,5vw,72px)}}
.about p{{color:var(--soft)}}
.pic{{display:flex;align-items:center;gap:22px;margin-bottom:22px}}
.pic img{{width:clamp(104px,13vw,144px);aspect-ratio:1;border-radius:50%;object-fit:cover;border:4px solid var(--hot);flex:none}}
.pic small{{display:block;color:var(--soft);font-size:15px;margin-top:6px}}
.cv{{list-style:none;padding:0;margin:0}}
.cv li{{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 16px;padding:16px 0;border-bottom:1px solid var(--line)}}
.cv b{{font-weight:600}}.cv span{{color:var(--soft);font-size:15px}}.cv small{{grid-column:1/-1;color:var(--soft);font-size:15px}}
.about .chips{{margin-top:26px}}
@media(max-width:820px){{.about .wrap{{grid-template-columns:minmax(0,1fr)}}}}
.faq{{max-width:860px}}
.faq details{{border-bottom:1px solid var(--line);padding:6px 0}}
.faq summary{{cursor:pointer;font:700 clamp(18px,1.8vw,21px) "Red Hat Display",sans-serif;padding:14px 0;list-style:none;display:flex;justify-content:space-between;gap:16px}}
.faq summary::after{{content:"+";color:var(--hot2);font-size:26px;line-height:1}}.faq details[open] summary::after{{content:"–"}}
.faq summary::-webkit-details-marker{{display:none}}
.faq p{{color:var(--soft);margin:0 0 16px}}
.contact .wrap{{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:clamp(28px,5vw,72px)}}
.contact .intro p{{color:var(--soft)}}
.direct{{list-style:none;padding:0;margin:24px 0 0}}
.direct li{{padding:12px 0;border-bottom:1px solid var(--line)}}
.direct span{{display:block;font-size:14px;color:var(--soft)}}
.direct a{{font-weight:600;text-decoration:none}}.direct a:hover{{color:var(--hot2)}}
form{{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:clamp(20px,3vw,32px);display:grid;gap:16px}}
label{{display:grid;gap:6px;font-weight:600;font-size:15px}}
input,textarea,select{{font:16px "Red Hat Text",sans-serif;padding:12px 14px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);width:100%}}
textarea{{min-height:140px;resize:vertical}}
.row2{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}}
#formnote{{margin:0;font-size:15px;color:var(--soft)}}
@media(max-width:820px){{.contact .wrap,.row2{{grid-template-columns:minmax(0,1fr)}}}}
</style>
<main>
<section class="hero" id="top"><div class="wrap">
  <div>
    <div class="me"><img src="img/asela.jpg" alt="Asela Madhushanka" width="64" height="64"><div><b>Asela Madhushanka</b><span>Edge AI and computer vision engineer · Dubai</span></div></div>
    <h1>Real-time computer vision that runs on the edge.</h1>
    <p class="lead">I build vision systems end to end: choosing the cameras and compute, collecting and labelling the data, training the models, and writing the GPU code that makes them fast enough on NVIDIA Jetson and other edge hardware.</p>
    <div class="ctas"><a class="btn hot book" href="#contact">Book a consultation</a><a class="btn ghost" href="#work">See my work</a></div>
    <ol class="steps-strip" aria-label="How a project runs"><li><b>Consult</b></li><li><b>Prototype</b> on real hardware</li><li><b>Deploy</b> on your device</li></ol>
  </div>
  <div class="wall" aria-label="Frames from my projects">{"".join(f'<figure><img src="{s}" alt="{esc(a)}"><figcaption>{esc(c)}</figcaption></figure>' for s, c, a in wall)}</div>
</div></section>

<section class="sec alt"><div class="wrap">
  <div class="head"><h2>What I do</h2><p>Three skills that usually sit in three different teams. Having them in one engineer is what gets a vision system from demo to deployment.</p></div>
  <div class="caps">{"".join(f'<div class="cap"><h3>{esc(t)}</h3><p>{esc(d)}</p><ul>{"".join(f"<li>{esc(x)}</li>" for x in li)}</ul></div>' for t, d, li in caps)}</div>
</div></section>

<section class="sec" id="work"><div class="wrap">
  <div class="head"><h2>Selected work</h2><p>Each one shows the hardware, the pipeline, the numbers, and where it fails, not just a screenshot with boxes on it.</p></div>
  <div class="cases">{cards}</div>
</div></section>

<section class="sec alt" id="services"><div class="wrap">
  <div class="head"><h2>How I can help</h2><p>Start with a short call, or bring me the whole project. Either way you work directly with the engineer doing the work.</p></div>
  <div class="svcs">{"".join(f'''<div class="svc{" main" if main else ""}"><div class="who">{esc(w)}</div><h3>{esc(t)}</h3><p>{esc(d)}</p><ul>{"".join(f"<li>{esc(x)}</li>" for x in li)}</ul><a class="btn {"hot" if main else "ghost"} {cls}" href="#contact">{esc(b)}</a></div>''' for w, t, d, li, (b, cls), main in services)}</div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="head"><h2>From first call to deployed system</h2><p>Most projects grow in three steps, and you can stop after any of them.</p></div>
  <ol class="steps">{"".join(f"<li><h3>{esc(t)}</h3><p>{esc(d)}</p></li>" for t, d in steps)}</ol>
  <div class="ways">{"".join(f"<div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>" for t, d in ways)}</div>
</div></section>

<section class="sec alt about" id="about"><div class="wrap">
  <div>
    <div class="pic"><img src="img/asela.jpg" alt="Asela Madhushanka" width="144" height="144"><div><h2>About me</h2><small>Edge AI and computer vision engineer, Dubai</small></div></div>
    <p>I'm Asela, an electronics and computer vision engineer based in Dubai. I like the part of AI that touches the real world: picking the sensor, wiring the cameras, writing the GPU code and making the model fast enough to be useful.</p>
    <p>I've led engineering teams, designed electronics, and built vision systems for manufacturing, robotics, safety monitoring and high-speed multi-camera capture.</p>
    {chips(tools)}
  </div>
  <ul class="cv">{"".join(f"<li><b>{esc(t)}</b><span>{esc(y)}</span><small>{esc(s)}</small></li>" for t, y, s in cv)}</ul>
</div></section>

<section class="sec" id="faq"><div class="wrap">
  <div class="head"><h2>Questions</h2><p>If yours isn't here, ask it in the form below.</p></div>
  <div class="faq">{"".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)}</div>
</div></section>

<section class="sec alt contact" id="contact"><div class="wrap">
  <div class="intro">
    <h2>Tell me what you're building</h2>
    <p style="margin-top:20px">Share your goal, your hardware and your timeline. I reply within one working day with questions or a first estimate.</p>
    <ul class="direct">
      <li><span>WhatsApp</span><a href="{LINKS['whatsapp']}">+971 54 162 0095</a></li>
      <li><span>LinkedIn</span><a href="{LINKS['linkedin']}">linkedin.com/in/asela-madhushanka</a></li>
      <li><span>GitHub</span><a href="{LINKS['github']}">github.com/AselaMViraj</a></li>
      <li><span>Prefer Upwork?</span><a href="{LINKS['upwork']}">I'm on Upwork too</a></li>
    </ul>
  </div>
  <form id="enquiry">
    <div class="row2">
      <label for="f-name">Name<input id="f-name" name="name" required autocomplete="name"></label>
      <label for="f-email">Email<input id="f-email" name="email" type="email" required autocomplete="email"></label>
    </div>
    <label for="f-service">What do you need?
      <select id="f-service" name="service"><option>Consultation</option><option>End-to-end build</option><option>Dataset creation</option><option>Something else</option></select>
    </label>
    <label for="f-msg">About your project<textarea id="f-msg" name="message" required placeholder="What you're building, the hardware you have or are considering, and your timeline"></textarea></label>
    <button class="btn hot" type="submit">Send enquiry</button>
    <p id="formnote" role="status"></p>
  </form>
</div></section>
</main>
""" + foot(root)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "work"), exist_ok=True)
    with open(os.path.join(here, "index.html"), "w") as f:
        f.write(home())
    for i, p in enumerate(PROJECTS):
        with open(os.path.join(here, "work", p["slug"] + ".html"), "w") as f:
            f.write(case_page(p, i))
    print(f"built index.html + {len(PROJECTS)} project pages")
