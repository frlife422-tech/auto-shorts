# Download the Poly Haven (CC0) textures, models and HDRIs the sets use into assets/polyhaven/.
# Usage: python3 fetch_assets.py [res]   (res default 1k; files already present are skipped)
import json, os, sys, urllib.request, concurrent.futures as cf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'polyhaven')
RES = sys.argv[1] if len(sys.argv) > 1 else '1k'

TEXTURES = [
    'wood_floor_deck', 'painted_plaster_wall', 'laminate_floor_02', 'white_plaster_02', 'long_white_tiles', 'marble_01', 'dirty_carpet',
    'rubber_tiles', 'painted_brick', 'concrete_wall_006', 'metal_plate', 'leather_red_02', 'brushed_concrete',
    'asphalt_02', 'concrete_pavement', 'red_brick_03', 'worn_brick_wall', 'painted_metal_shutter', 'kitchen_wood', 'fabric_leather_02',
    'denim_fabric', 'interior_tiles', 'terrazzo_tiles', 'checkered_pavement_tiles',
    # city exteriors
    'leafy_grass', 'herringbone_pavement', 'cobblestone_floor_04', 'square_concrete_pavers', 'clay_roof_tiles_02', 'grey_roof_tiles_02',
    'bark_brown_02', 'white_stucco', 'white_sandstone_bricks', 'granite_tile', 'corrugated_iron', 'weathered_plank_siding', 'wooden_planks',
]
MODELS = [
    # apartment
    'sofa_02', 'sofa_03', 'modern_coffee_table_01', 'Television_01', 'television_02', 'gaming_console', 'potted_plant_01', 'potted_plant_04',
    'modern_ceiling_lamp_01', 'ceiling_fan', 'wall_clock', 'hanging_picture_frame_01', 'hanging_picture_frame_02', 'painted_wooden_shelves',
    'electric_stove', 'vintage_microwave', 'cardboard_box_01', 'desk_lamp_arm_01', 'bar_chair_round_01', 'side_table_01', 'decorative_book_set_01',
    'ArmChair_01', 'Ottoman_01', 'wooden_bookshelf_worn', 'boombox', 'rubber_duck_toy', 'vintage_electric_kettle', 'modern_arm_chair_01',
    'book_encyclopedia_set_01', 'alarm_clock_01', 'classic_laptop', 'hamburger_buns', 'bananas', 'plastic_bottle_gallon',
    # gym
    'mounted_fluorescent_lights', 'hanging_industrial_lamp', 'WetFloorSign_01', 'metal_trash_can', 'steel_frame_shelves_01', 'worn_metal_rack',
    'fire_alarm', 'korean_fire_extinguisher_01', 'metal_stool_01', 'industrial_wall_lamp',
    # street / alley
    'modular_urban_apartments_facade', 'modular_fire_escape', 'street_lamp_01', 'street_lamp_02', 'fire_hydrant', 'rollershutter_door',
    'rollershutter_window_01', 'utility_box_01', 'covered_car', 'concrete_road_barrier', 'water_manhole_cover', 'security_light',
    'exterior_aircon_unit', 'modular_metal_gutter', 'Barrel_01', 'street_rat', 'modular_street_seating', 'security_camera_01',
    'modular_airduct_rectangular_01', 'utility_box_02',
    # pizzeria interior / supermarket
    'round_wooden_table_01', 'dining_chair_02', 'painted_wooden_chair_01', 'wine_bottles_01', 'wine_barrel_01', 'potted_plant_02',
    'wooden_crate_01', 'wooden_crate_02', 'food_apple_01', 'food_lime_01', 'food_avocado_01', 'food_pears_asian_01', 'food_kiwi_01',
    'plastic_crate_01', 'russian_food_cans_01', 'long_life_food', 'wicker_basket_01', 'trashbag', 'brass_pan_01',
    # city exteriors
    'standing_chalkboard_01', 'outdoor_table_chair_set_01', 'planter_box_01', 'planter_box_03', 'planter_pot_clay', 'wooden_picnic_table',
    'shrub_sorrel_01', 'anthurium_botany_01', 'flower_empodium', 'fern_02', 'football', 'garden_gnome', 'old_tyre', 'hand_truck',
]
HDRIS = []   # filled from the command line list below if wanted


def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return 0
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'asset-fetch/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest + '.part', 'wb') as f: f.write(r.read())
    os.replace(dest + '.part', dest); return os.path.getsize(dest)


def files(aid):
    req = urllib.request.Request(f'https://api.polyhaven.com/files/{aid}', headers={'User-Agent': 'asset-fetch/1.0'})
    return json.load(urllib.request.urlopen(req, timeout=60))


def jobs():
    out = []
    for t in TEXTURES:
        f = files(t)
        for key, kind in (('Diffuse', 'diff'), ('nor_gl', 'nor_gl'), ('Rough', 'rough')):
            if key in f and RES in f[key]:
                out.append((f[key][RES]['jpg']['url'], os.path.join(ROOT, 'tex', f'{t}_{kind}_{RES}.jpg')))
    for m in MODELS:
        f = files(m)
        if 'gltf' not in f:
            print('no gltf for', m, list(f)); continue
        g = f['gltf'][RES]['gltf'] if RES in f['gltf'] else next(iter(f['gltf'].values()))['gltf']
        base = os.path.join(ROOT, 'models', m)
        out.append((g['url'], os.path.join(base, os.path.basename(g['url']))))
        for rel, inc in g.get('include', {}).items():
            out.append((inc['url'], os.path.join(base, rel)))
    for h in HDRIS:
        f = files(h)
        out.append((f['hdri']['2k']['hdr']['url'], os.path.join(ROOT, 'hdri', f'{h}_2k.hdr')))
    return out


if __name__ == '__main__':
    if len(sys.argv) > 2: HDRIS[:] = sys.argv[2].split(',')
    js = jobs()
    with cf.ThreadPoolExecutor(8) as ex:
        n = sum(ex.map(lambda j: get(*j), js))
    print(f'{len(js)} files, {n / 1e6:.1f} MB downloaded')
