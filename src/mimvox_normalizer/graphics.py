"""What the graphics card is doing now, for the training page."""

import subprocess
import sys
from pathlib import Path

import torch

# On Windows a full card goes on in the PC's memory, 4 times slower, instead of reporting an error.
MEMORY_SHARE = {"win32": 0.9, "linux": 0.85}


def device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def short_numbers() -> bool:
    """Whether bfloat16 helps. Cards that only imitate it are 3 times slower with it (GTX 1650)."""
    return not torch.cuda.is_available() or torch.cuda.is_bf16_supported(including_emulation=False)


def stay_in_memory() -> None:
    if torch.cuda.is_available():
        torch.cuda.set_per_process_memory_fraction(MEMORY_SHARE[sys.platform])


def name() -> str:
    return torch.cuda.get_device_name() if torch.cuda.is_available() else "processor"


def _nvidia() -> dict[str, float]:
    fields = ("utilization.gpu", "temperature.gpu", "memory.used", "memory.total", "power.draw")
    command = ["nvidia-smi", "--query-gpu=" + ",".join(fields), "--format=csv,noheader,nounits"]
    values = subprocess.run(command, capture_output=True, text=True, timeout=5, check=True).stdout.splitlines()[0]
    use, heat, used, total, power = (float(v) for v in values.split(","))
    return {"use": use, "heat": heat, "memory": used / 1024, "memory_total": total / 1024, "power": power}


def _amd() -> dict[str, float]:
    cards = [p.parent for p in Path("/sys/class/drm").glob("card*/device/gpu_busy_percent")]
    card = max(cards, key=lambda c: int((c / "mem_info_vram_total").read_text()))
    sensors = next((card / "hwmon").iterdir())

    def value(file: Path) -> float:
        return float(file.read_text())

    out = {
        "use": value(card / "gpu_busy_percent"),
        "heat": value(sensors / "temp1_input") / 1000,
        "memory": value(card / "mem_info_vram_used") / 1024**3,
        "memory_total": value(card / "mem_info_vram_total") / 1024**3,
    }
    power = next((sensors / n for n in ("power1_average", "power1_input") if (sensors / n).exists()), None)
    return out | ({"power": value(power) / 1e6} if power else {})


def state() -> dict[str, float]:
    if not torch.cuda.is_available():
        return {}
    try:
        return _amd() if torch.version.hip else _nvidia()
    except OSError, ValueError, StopIteration, subprocess.SubprocessError:
        return {}
