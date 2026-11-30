"""Scene reset and color management (Blender 5.x, Cycles CPU).
Axes: X = forward, Y = left, Z = up. Units: meters."""
import warnings
import bpy

warnings.filterwarnings('ignore', category=DeprecationWarning)


def reset(look='AgX - Medium High Contrast', exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.01
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    try:
        cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        cy.denoising_prefilter = 'ACCURATE'
    except Exception:
        pass
    cy.max_bounces = 10
    cy.diffuse_bounces = 4
    cy.glossy_bounces = 6
    cy.transmission_bounces = 8
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 4.0
    cy.blur_glossy = 0.5
    sc.render.film_transparent = True  # composited over pure white afterwards
    sc.render.use_persistent_data = True
    # AgX keeps bright paint from clipping; Medium High Contrast gives catalog punch
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = look
    except Exception:
        sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0
    sc.render.image_settings.color_depth = '8'
    return sc


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def mesh_objects(exclude=('floor',)):
    return [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in exclude
            and not o.name.startswith('floor')]
