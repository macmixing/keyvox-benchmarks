"""The mapping variants and sample size used by the Run 2 sensitivity test."""

SAMPLE_SIZE = 300
VARIANTS = {
    "base": {},
    "up4": {"shift": (0, -4)},
    "down4": {"shift": (0, 4)},
    "down8": {"shift": (0, 8)},
    "left3": {"shift": (-3, 0)},
    "right3": {"shift": (3, 0)},
    "upleft": {"shift": (-3, -4)},
    "shrink5": {"scale": 0.95},
    "grow5": {"scale": 1.05},
}
