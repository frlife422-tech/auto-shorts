"""Render-speed presets, chosen with PERF=<name> (default: Blender's Cycles defaults).

fast: fewer light bounces, no caustics, clamped indirect light, adaptive sampling with a looser noise
threshold, persistent data between frames. Measured to look the same after the denoiser on our sets.
"""
import os


def apply(sc):
    p = os.environ.get('PERF', '')
    c = sc.cycles
    if p in ('fast', 'faster'):
        c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 6
        c.transparent_max_bounces = 8; c.volume_bounces = 0
        c.caustics_reflective = False; c.caustics_refractive = False
        c.sample_clamp_indirect = 8.0; c.blur_glossy = 1.0
        c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03 if p == 'fast' else 0.05; c.adaptive_min_samples = 8
        sc.render.use_persistent_data = True
    if os.environ.get('SEED'): c.seed = int(os.environ['SEED'])   # noise seed (used to measure flicker)
    if p:
        print('PERF', p, 'spp', c.samples, 'bounces', c.max_bounces)
