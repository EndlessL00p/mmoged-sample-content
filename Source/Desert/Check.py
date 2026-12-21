"""Validate both styles through the common glTF contract."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
src = Path(__file__).resolve().parent
sys.path.insert(0,str(src.parent))
import Check as common

def validate(palace):
    style = 'DesertPalace' if palace else 'DesertWestern'
    kit = common.ROOT/'Kits'/style
    rules = {n:common.RULES[n] for n in ('WallPlain','WallWindow','Door','Corner','RoofDeck','RoofEdge','RoofCorner')}
    rules['WallPlain'] = ('Wall',120,common.WALL)
    rules['Door'] = ('Wall',500,common.WALL)
    for n in ('Road','Paving','YardPaving'):
        rules[n] = common.RULES[n]
    materials = ['Plaster','Timber','Glass','PackedEarth','Dust']
    for part in ['Guideway','Pier','Shuttle','Beacon']:
        rules[part]=('Street',500,None)
    if palace:
        materials += ['Metal','Lens','Bloom','PalmLeaf','Flagstone','Stucco','Zellij','Water']
        rules.update(Oleander=('Street',1500,None),Portal=rules['Door'],Cupola=common.RULES['Vent'],Gallery=common.RULES['Balcony'],
                     Lantern=('Street',400,None))
        rules.update(Arcade=common.RULES['Shopfront'],Pool=common.RULES['Paving'],
                     Fountain=('Street',500,None),Palm=('Street',5000,None))
        palettes = [('Amber',[.89,.52,.31],[.22,.13,.09]),('Ivory',[1,.88,.65],[.23,.14,.11])]
    else:
        materials += ['Boardwalk','Lens','Metal','Canvas']
        for name in ['WaterTower','WindPump','Tank']:
            rules[name] = common.RULES['Vent']
        rules.update(Balcony=common.RULES['Balcony'],Exchange=common.RULES['Shopfront'],
                     Relay=common.RULES['Vent'],Cargo=('Street',500,None))
        rules.update(SolarMast=('Street',500,None),Porch=common.RULES['Shopfront'],WallSign=('Wall',300,common.WALL),Rail=('Street',500,None))
        palettes = [('Oxide',[.80,.33,.18],[.35,.23,.17]),('Bone',[.96,.78,.55],[.2,.28,.29])]
    assert set(rules)=={p.stem for p in kit.glob('*.gltf')}
    lines = ['Kit: '+style,'Module: 4.0','Storey: 3.0','Pieces:']
    for n in rules:
        print(style,n,flush=True)
        lines.append(common.check(n,kit,rules,materials,'Plaster'))
    lines.append('Materials:')
    for n in materials:
        tint = ', Tinted: true' if n in ('Plaster','Timber') else ''
        lines.append(f'  - {{Name: {n}, Textures: Materials/{n}{tint}}}')
    lines.append('Palettes:')
    for n,p,t in palettes:
        lines.append(f'  - {{Name: {n}, Plaster: {p}, Timber: {t}}}')
    (kit/'Kit.yaml').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Checks require assertions')
    for palace in [False,True]:
        validate(palace)
