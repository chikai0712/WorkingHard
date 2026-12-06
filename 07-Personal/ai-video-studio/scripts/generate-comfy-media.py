#!/usr/bin/env python3
"""
Generate local ComfyUI media assets (ZERO cloud credits — 100% local Apple Silicon MPS):
  1. `--bgm`:   90s upbeat tech-explainer instrumental BGM using `ace_step_1.5_turbo_aio.safetensors`
  2. `--clips`: 3 funny 3D restaurant B-roll clips (S03, S05, S10) using `wan2.2_ti2v_5B_fp16.safetensors`
                + `wan2.2_vae.safetensors` + `umt5_xxl_fp16.safetensors`, normalized to 5.0s @ 30fps H.264
                and automatically wired into `episode.json`!

Usage:
  .venv/bin/python scripts/generate-comfy-media.py episodes/ep01-php2shell/episode.json --bgm
  .venv/bin/python scripts/generate-comfy-media.py episodes/ep01-php2shell/episode.json --clips
  .venv/bin/python scripts/generate-comfy-media.py episodes/ep01-php2shell/episode.json --bgm --clips
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

COMFY_URL = os.environ.get("COMFY_URL", "http://127.0.0.1:8188")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"

CLIP_SPECS = [
    {
        "scene_id": "S03",
        "filename": "clip-01-kitchen-panic.mp4",
        "seed": 1031,
        "prompt": (
            "Pixar-style bright 3D cartoon animation inside a lively modern restaurant kitchen. "
            "A huge stack of white printed order tickets pours rapidly onto a small stainless steel counter "
            "while a red warning light flashes above. A panicked cartoon chef in a tall white chef hat "
            "drops his spatula in shock and sprints comically toward the back door while veggies bounce on the table. "
            "Bright cheerful studio lighting, crisp colorful 3D animation, smooth camera motion."
        ),
    },
    {
        "scene_id": "S05",
        "filename": "clip-02-waiter-note.mp4",
        "seed": 1052,
        "prompt": (
            "Pixar-style bright 3D cartoon animation inside a sunny cozy cafe dining room. "
            "A sneaky cartoon customer wearing sunglasses sits at Table 5 and slyly places a bright yellow sticky note "
            "on the wooden table with a mischievous grin. A friendly clueless waiter in a neat vest and red bowtie "
            "pulls an old sticky note out of his apron pocket, looks surprised, then enthusiastically salutes and hands over "
            "a shiny golden key. Expressive clean 3D comedy animation, bright warm lighting, smooth motion."
        ),
    },
    {
        "scene_id": "S10",
        "filename": "clip-03-shift-change.mp4",
        "seed": 1103,
        "prompt": (
            "Pixar-style bright 3D cartoon animation in a bright restaurant kitchen hallway. "
            "A cheerful restaurant manager holds a green megaphone and waves. Tired sleepy chefs in older aprons "
            "walk out the left exit door waving goodbye, while a fresh energetic team of smiling chefs in crisp clean "
            "white uniforms marches happily in from the right. Bright daylight, colorful clean 3D animation, smooth motion."
        ),
    },
]

NEGATIVE_PROMPT = (
    "dark, gloomy, horror, blurry, distorted faces, text watermark, low quality, static image, flickering, deformed hands"
)


def comfy_post(path: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{COMFY_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"ComfyUI HTTP {e.code}: {body}") from e


def comfy_get(path: str) -> dict:
    with urllib.request.urlopen(f"{COMFY_URL}{path}", timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def comfy_download(filename: str, subfolder: str, file_type: str, dest: Path) -> None:
    qs = urllib.parse.urlencode({"filename": filename, "subfolder": subfolder, "type": file_type})
    with urllib.request.urlopen(f"{COMFY_URL}/view?{qs}", timeout=120) as resp:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(resp.read())


def wait_for_output(prompt_id: str, output_keys: tuple[str, ...], timeout_sec: int = 900) -> dict:
    start = time.time()
    while time.time() - start < timeout_sec:
        hist = comfy_get(f"/history/{prompt_id}")
        if prompt_id in hist:
            entry = hist[prompt_id]
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI error: {json.dumps(status, ensure_ascii=False)}")
            outputs = entry.get("outputs", {})
            for node_out in outputs.values():
                for key in output_keys:
                    items = node_out.get(key)
                    if items:
                        return items[0]
            if status.get("completed"):
                raise RuntimeError(f"ComfyUI completed without expected output {output_keys}: {json.dumps(outputs)}")
        time.sleep(2.5)
    raise TimeoutError(f"ComfyUI prompt {prompt_id} timed out after {timeout_sec}s")


def build_acestep_bgm_workflow(duration_sec: float = 90.0) -> dict:
    return {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": "ace_step_1.5_turbo_aio.safetensors"},
        },
        "2": {
            "class_type": "ModelSamplingAuraFlow",
            "inputs": {"model": ["1", 0], "shift": 3.0},
        },
        "3": {
            "class_type": "TextEncodeAceStepAudio1.5",
            "inputs": {
                "clip": ["1", 1],
                "tags": (
                    "upbeat light tech explainer background music, cheerful pizzicato strings, "
                    "soft marimba, crisp clean modern beat, bright positive documentary groove, "
                    "instrumental only, no vocals, clean mix"
                ),
                "lyrics": "[Instrumental]",
                "seed": 202612,
                "bpm": 114,
                "duration": duration_sec,
                "timesignature": "4",
                "language": "en",
                "keyscale": "C major",
                "generate_audio_codes": True,
                "cfg_scale": 2.0,
                "temperature": 0.85,
                "top_p": 0.9,
                "top_k": 0,
                "min_p": 0.0,
            },
        },
        "4": {
            "class_type": "ConditioningZeroOut",
            "inputs": {"conditioning": ["3", 0]},
        },
        "5": {
            "class_type": "EmptyAceStep1.5LatentAudio",
            "inputs": {"seconds": duration_sec, "batch_size": 1},
        },
        "6": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["2", 0],
                "positive": ["3", 0],
                "negative": ["4", 0],
                "latent_image": ["5", 0],
                "seed": 202612,
                "steps": 8,
                "cfg": 1.0,
                "sampler_name": "euler",
                "scheduler": "simple",
                "denoise": 1.0,
            },
        },
        "7": {
            "class_type": "VAEDecodeAudio",
            "inputs": {"samples": ["6", 0], "vae": ["1", 2]},
        },
        "8": {
            "class_type": "SaveAudioMP3",
            "inputs": {
                "audio": ["7", 0],
                "filename_prefix": "ai-video-studio/ep01-php2shell/bgm",
                "quality": "V0",
            },
        },
    }


def build_wan22_clip_workflow(prompt: str, seed: int, prefix: str) -> dict:
    # Wan 2.2 TI2V 5B native dimensions are multiples of 32 (768x448 ~ 16:9, 73 frames @ 24fps = 3.04s -> smoothed to 5.0s @ 30fps)
    return {
        "1": {
            "class_type": "UNETLoader",
            "inputs": {
                "unet_name": "wan2.2_ti2v_5B_fp16.safetensors",
                "weight_dtype": "default",
            },
        },
        "2": {
            "class_type": "ModelSamplingSD3",
            "inputs": {"model": ["1", 0], "shift": 8.0},
        },
        "3": {
            "class_type": "CLIPLoader",
            "inputs": {
                "clip_name": "umt5_xxl_fp16.safetensors",
                "type": "wan",
                "device": "default",
            },
        },
        "4": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": "wan2.2_vae.safetensors"},
        },
        "5": {
            "class_type": "CLIPTextEncode",
            "inputs": {"clip": ["3", 0], "text": prompt},
        },
        "6": {
            "class_type": "CLIPTextEncode",
            "inputs": {"clip": ["3", 0], "text": NEGATIVE_PROMPT},
        },
        "7": {
            "class_type": "Wan22ImageToVideoLatent",
            "inputs": {
                "vae": ["4", 0],
                "width": 640,
                "height": 384,
                "length": 49,
                "batch_size": 1,
            },
        },
        "8": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["2", 0],
                "positive": ["5", 0],
                "negative": ["6", 0],
                "latent_image": ["7", 0],
                "seed": seed,
                "steps": 14,
                "cfg": 5.0,
                "sampler_name": "uni_pc",
                "scheduler": "simple",
                "denoise": 1.0,
            },
        },
        "9": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["8", 0], "vae": ["4", 0]},
        },
        "10": {
            "class_type": "CreateVideo",
            "inputs": {"images": ["9", 0], "fps": 24.0},
        },
        "11": {
            "class_type": "SaveVideo",
            "inputs": {
                "video": ["10", 0],
                "filename_prefix": prefix,
                "format": "mp4",
                "format.codec": "h264",
            },
        },
    }


def normalize_clip_to_5s_30fps(raw_mp4: Path, final_mp4: Path) -> None:
    dur_res = subprocess.run(
        [
            FFPROBE,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(raw_mp4),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    src_dur = max(0.5, float(dur_res.stdout.strip()))
    # Stretch gently (or keep natural pace) to exact 5.0s @ 30fps so Remotion <Loop durationInFrames={150}> is seamless
    pts_factor = 5.0 / src_dur
    subprocess.run(
        [
            FFMPEG,
            "-y",
            "-i",
            str(raw_mp4),
            "-vf",
            f"setpts={pts_factor:.4f}*PTS,scale=1280:720:flags=lanczos,fps=30",
            "-t",
            "5.0",
            "-an",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "20",
            str(final_mp4),
        ],
        capture_output=True,
        check=True,
    )


def build_flux2_klein_workflow(prompt: str, seed: int, prefix: str) -> dict:
    # FLUX.2 Klein 4B (4-step distilled) + Qwen3-4B text encoder + FLUX.2 VAE
    return {
        "1": {
            "class_type": "UNETLoader",
            "inputs": {
                "unet_name": "flux-2-klein-4b.safetensors",
                "weight_dtype": "default",
            },
        },
        "2": {
            "class_type": "CLIPLoader",
            "inputs": {
                "clip_name": "qwen_3_4b.safetensors",
                "type": "flux2",
                "device": "default",
            },
        },
        "3": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": "flux2-vae.safetensors"},
        },
        "4": {
            "class_type": "CLIPTextEncode",
            "inputs": {"clip": ["2", 0], "text": prompt},
        },
        "5": {
            "class_type": "ConditioningZeroOut",
            "inputs": {"conditioning": ["4", 0]},
        },
        "6": {
            "class_type": "EmptyFlux2LatentImage",
            "inputs": {"width": 1280, "height": 720, "batch_size": 1},
        },
        "7": {
            "class_type": "RandomNoise",
            "inputs": {"noise_seed": seed},
        },
        "8": {
            "class_type": "KSamplerSelect",
            "inputs": {"sampler_name": "euler"},
        },
        "9": {
            "class_type": "Flux2Scheduler",
            "inputs": {"steps": 4, "width": 1280, "height": 720},
        },
        "10": {
            "class_type": "CFGGuider",
            "inputs": {
                "model": ["1", 0],
                "positive": ["4", 0],
                "negative": ["5", 0],
                "cfg": 1.0,
            },
        },
        "11": {
            "class_type": "SamplerCustomAdvanced",
            "inputs": {
                "noise": ["7", 0],
                "guider": ["10", 0],
                "sampler": ["8", 0],
                "sigmas": ["9", 0],
                "latent_image": ["6", 0],
            },
        },
        "12": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["11", 0], "vae": ["3", 0]},
        },
        "13": {
            "class_type": "SaveImage",
            "inputs": {"images": ["12", 0], "filename_prefix": prefix},
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("episode_json")
    parser.add_argument("--bgm", action="store_true")
    parser.add_argument("--stills", action="store_true", help="Generate 3 Pixar-3D restaurant stills via FLUX.2 Klein 4B")
    parser.add_argument("--clips", action="store_true")
    args = parser.parse_args()

    ep_path = Path(args.episode_json).resolve()
    project_root = Path(__file__).resolve().parent.parent
    episode = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = episode["id"]
    public_ep_dir = project_root / "public" / "episodes" / ep_id
    clips_dir = public_ep_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    if args.stills:
        for spec in CLIP_SPECS:
            sid = spec["scene_id"]
            png_name = Path(spec["filename"]).stem + ".png"
            print(f"[{sid}] Generating 1280x720 Pixar-3D artwork ({png_name}) via FLUX.2 Klein 4B...")
            prefix = f"ai-video-studio/{ep_id}/{Path(png_name).stem}"
            res = comfy_post("/prompt", {"prompt": build_flux2_klein_workflow(spec["prompt"], spec["seed"], prefix)})
            info = wait_for_output(res["prompt_id"], ("images",), timeout_sec=300)
            dest_png = clips_dir / png_name
            comfy_download(info["filename"], info.get("subfolder", ""), info.get("type", "output"), dest_png)
            for scene in episode["scenes"]:
                if scene["id"] == sid:
                    scene["data"]["imagePath"] = f"episodes/{ep_id}/clips/{png_name}"
            ep_path.write_text(json.dumps(episode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"    -> Saved & wired artwork: {dest_png} ({dest_png.stat().st_size // 1024} KB)")

    if args.bgm:
        print("[BGM] Submitting 90s instrumental track to ComfyUI ACE-Step 1.5 Turbo...")
        res = comfy_post("/prompt", {"prompt": build_acestep_bgm_workflow(90.0)})
        info = wait_for_output(res["prompt_id"], ("audio", "audios"), timeout_sec=300)
        bgm_dest = public_ep_dir / "bgm.mp3"
        comfy_download(info["filename"], info.get("subfolder", ""), info.get("type", "output"), bgm_dest)
        episode["bgmPath"] = f"episodes/{ep_id}/bgm.mp3"
        ep_path.write_text(json.dumps(episode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"    -> Saved & wired BGM: {bgm_dest} ({bgm_dest.stat().st_size // 1024} KB)")

    if args.clips:
        for spec in CLIP_SPECS:
            sid = spec["scene_id"]
            fname = spec["filename"]
            final_mp4 = clips_dir / fname
            if final_mp4.exists() and final_mp4.stat().st_size > 50_000:
                print(f"[{sid}] Skipping existing {fname} ({final_mp4.stat().st_size // 1024} KB)")
                for scene in episode["scenes"]:
                    if scene["id"] == sid:
                        scene["data"]["clipPath"] = f"episodes/{ep_id}/clips/{fname}"
                ep_path.write_text(json.dumps(episode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                continue
            print(f"[{sid}] Submitting Wan 2.2 TI2V 5B clip ({fname}) to ComfyUI...")
            prefix = f"ai-video-studio/{ep_id}/{Path(fname).stem}"
            res = comfy_post("/prompt", {"prompt": build_wan22_clip_workflow(spec["prompt"], spec["seed"], prefix)})
            info = wait_for_output(res["prompt_id"], ("images", "videos", "gifs"), timeout_sec=1800)
            raw_mp4 = clips_dir / f"_raw_{fname}"
            comfy_download(info["filename"], info.get("subfolder", ""), info.get("type", "output"), raw_mp4)
            normalize_clip_to_5s_30fps(raw_mp4, final_mp4)
            raw_mp4.unlink(missing_ok=True)

            # Wire clipPath directly into matching scene in episode.json
            for scene in episode["scenes"]:
                if scene["id"] == sid:
                    scene["data"]["clipPath"] = f"episodes/{ep_id}/clips/{fname}"
            ep_path.write_text(json.dumps(episode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"    -> Saved & wired clip: {final_mp4} ({final_mp4.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
