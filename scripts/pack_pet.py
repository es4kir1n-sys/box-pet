"""Pack and verify native Box-pet animation frames and their playback previews."""

import argparse
import bisect
import itertools
import json
import re
import sys
import tempfile
import zipfile
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SIZE = 48
ACTIONS = ('idle', 'walk', 'sleep', 'interact')
FACING = ('front', 'left', 'right')
FORMAT = 'box-pet-sprites'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_header(data):
    require(isinstance(data['id'], str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', data['id']),
            'id must be lowercase words separated by hyphens')
    require(isinstance(data['name'], str) and data['name'].strip(), 'name must be nonempty')
    ground = data['ground']
    require(isinstance(ground, list) and len(ground) == 2
            and all(type(n) is int and 1 <= n < SIZE - 1 for n in ground), 'invalid ground anchor')
    require(set(data['animations']) == set(ACTIONS), 'expected idle, walk, sleep and interact')


def check_clip(name, clip):
    require(clip['facing'] in FACING, f'{name} has an invalid facing direction')
    require(name != 'walk' or clip['facing'] != 'front',
            'walk needs a visible screen-left or screen-right pose and matching facing')
    require(2 <= len(clip['frames']) <= 12, f'{name} needs 2–12 frames')


def check_duration(duration):
    require(type(duration) is int and 30 <= duration <= 2000 and duration % 10 == 0,
            'duration must be a multiple of 10 between 30 and 2000 ms')


def check_frame(frame, label):
    require(frame.mode == 'RGBA' and frame.size == (SIZE, SIZE), f'{label} must be a 48×48 RGBA PNG')
    alpha = frame.getchannel('A')
    bounds = alpha.getbbox()
    require(bounds and min(bounds[:2]) >= 1 and max(bounds[2:]) < SIZE, f'{label} must have a transparent border')
    require(sum(alpha.histogram()[1:255]) == 0, f'{label} has partial alpha')
    pixels = frame.load()
    edge = [pixels[x, y][:3] for y in range(1, SIZE-1) for x in range(1, SIZE-1)
            if pixels[x, y][3] and any(not pixels[x+dx, y+dy][3]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    white = sum(min(rgb) >= 232 and max(rgb) - min(rgb) <= 12 for rgb in edge)
    require(white < len(edge) * 0.8, f'{label} has a white outer rim; use the dark contour from the references')


def check_motion(frames, action):
    distinct = {frame.tobytes() for frame, _ in frames}
    require(len(distinct) >= 2, f'{action} needs visibly different frames')


def read_frames(source):
    data = json.loads(source.read_text(encoding='utf-8-sig'))
    check_header(data)
    clips = {}
    for name in ACTIONS:
        clip = data['animations'][name]
        check_clip(name, clip)
        frames = []
        for file, duration in clip['frames']:
            check_duration(duration)
            path = (source.parent / file).resolve()
            require(path.is_relative_to(source.parent), f'{file} must be inside the source folder')
            with Image.open(path) as frame:
                require(frame.format == 'PNG' and frame.n_frames == 1, f'{file} must be a static PNG')
                check_frame(frame, file)
                clean = Image.new('RGBA', frame.size)
                clean.alpha_composite(frame)
                frames.append((clean, duration))
        check_motion(frames, name)
        clips[name] = frames
    return data, clips


def write_atlas(folder, data, clips):
    atlas = Image.new('RGBA', (max(map(len, clips.values())) * SIZE, len(ACTIONS) * SIZE))
    metadata = {key: data[key] for key in ('id', 'name', 'ground')}
    metadata.update(format=FORMAT, version=1, frameSize=[SIZE, SIZE], animations={})
    for row, action in enumerate(ACTIONS):
        entry = {'loop': action != 'interact', 'facing': data['animations'][action]['facing'], 'frames': []}
        for col, (frame, duration) in enumerate(clips[action]):
            x, y = col * SIZE, row * SIZE
            atlas.paste(frame, (x, y))
            entry['frames'].append({'rect': [x, y, SIZE, SIZE], 'durationMs': duration})
        metadata['animations'][action] = entry
    atlas.save(folder / 'atlas.png', optimize=True)
    (folder / 'pet.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    with zipfile.ZipFile(folder / 'pet.boxpet.zip', 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name in ('atlas.png', 'pet.json'):
            archive.write(folder / name, name)


def write_previews(folder, clips, walk_facing):
    labels = ('Idle', 'Walk', 'Sleep', 'Interact')
    paper, ink = '#fbf2e7', '#402d3d'
    cards = ('#dedbd0', '#d7e5dc', '#e2dded', '#f4ded5')
    board = Image.new('RGB', (750, 237), paper)
    draw = ImageDraw.Draw(board)
    draw.text((23, 16), 'Box-pet', fill=ink, font=ImageFont.load_default(size=23))
    for i, (label, card) in enumerate(zip(labels, cards)):
        x = 23 + i * 178
        draw.rounded_rectangle((x, 54, x + 169, 221), 10, fill=card)
        draw.text((x + 84, 202), label, fill=ink, font=ImageFont.load_default(size=14), anchor='mm')

    ends = {name: list(itertools.accumulate(time for _, time in frames)) for name, frames in clips.items()}
    span = max(3600, ends['interact'][-1] + 1600)
    if span % 10:
        span += 10 - span % 10
    active = {name: [pair[0].resize((144, 144), Image.Resampling.NEAREST) for pair in frames]
              for name, frames in clips.items()}

    def at(name, moment):
        return bisect.bisect_right(ends[name], moment % ends[name][-1])

    times = {0, span}
    for name, timeline in ends.items():
        interval = timeline[-1]
        cycles = range(0, span, interval) if name != 'interact' else [0]
        times.update(start + end for start in cycles for end in timeline if start + end < span)

    ordered = sorted(times)
    overview = []
    for moment in ordered[:-1]:
        image = board.copy()
        for i, name in enumerate(ACTIONS):
            action = 'idle' if name == 'interact' and moment >= ends['interact'][-1] else name
            tile = active[action][at(action, moment)]
            image.paste(tile, (36 + i * 178, 48), tile)
        overview.append(image)
    overview[0].save(folder / 'overview.gif', save_all=True, append_images=overview[1:],
                     duration=[b - a for a, b in itertools.pairwise(ordered)], loop=0, disposal=2, optimize=False)

    for name, frames in clips.items():
        playback = frames + [clips['idle'][0]] if name == 'interact' else frames
        images = [frame.resize((192, 192), Image.Resampling.NEAREST) for frame, _ in playback]
        options = {'loop': 0} if name != 'interact' else {}
        images[0].save(folder / f'{name}.gif', save_all=True, append_images=images[1:],
                       duration=[duration for _, duration in playback], disposal=2, optimize=False, **options)

    travel, durations = [], []
    walk = clips['walk']
    leg_ms = 2 * sum(duration for _, duration in walk)
    for direction in ('right', 'left'):
        elapsed = 0
        for tile, duration in walk * 2:
            distance = round(44 * elapsed / leg_ms)
            x = 2 + (distance if direction == 'right' else 44 - distance)
            pose = tile if direction == walk_facing else tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            canvas = Image.new('RGB', (96, SIZE), '#312f39')
            canvas.paste(pose, (x, 0), pose)
            travel.append(canvas.resize((288, 144), Image.Resampling.NEAREST))
            durations.append(duration)
            elapsed += duration
    travel[0].save(folder / 'walk-travel.gif', save_all=True, append_images=travel[1:],
                   duration=durations, loop=0, disposal=2)


def verify(archive):
    with zipfile.ZipFile(archive) as pack:
        require(sorted(pack.namelist()) == ['atlas.png', 'pet.json'], 'expected atlas.png and pet.json')
        data = json.loads(pack.read('pet.json'))
        require(data['format'] == FORMAT and data['version'] == 1 and data['frameSize'] == [SIZE, SIZE],
                'unsupported format')
        check_header(data)
        with Image.open(BytesIO(pack.read('atlas.png'))) as img:
            require(img.format == 'PNG' and img.mode == 'RGBA' and img.n_frames == 1, 'bad atlas image')
            expected = (max(len(clip['frames']) for clip in data['animations'].values()) * SIZE, len(ACTIONS) * SIZE)
            require(img.size == expected, 'bad atlas dimensions')
            for row, name in enumerate(ACTIONS):
                clip = data['animations'][name]
                check_clip(name, clip)
                require(clip['loop'] is (name != 'interact'), f'{name} loop flag is wrong')
                frames = []
                for col, frame in enumerate(clip['frames']):
                    x, y = col * SIZE, row * SIZE
                    require(frame['rect'] == [x, y, SIZE, SIZE], f'{name} frame rectangle is wrong')
                    duration = frame['durationMs']
                    check_duration(duration)
                    tile = img.crop((x, y, x + SIZE, y + SIZE))
                    check_frame(tile, f'{name} frame {col}')
                    frames.append((tile, duration))
                check_motion(frames, name)
    print(f'{data["id"]}: ' + ', '.join(f'{name} {len(data["animations"][name]["frames"])} frames' for name in ACTIONS))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest='command', required=True)
    build = subcommands.add_parser('build')
    build.add_argument('source', type=Path)
    build.add_argument('output', type=Path)
    check = subcommands.add_parser('verify')
    check.add_argument('archive', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'verify':
            verify(args.archive)
        else:
            data, clips = read_frames(args.source.resolve())
            target = args.output.resolve()
            require(not target.exists(), f'choose a new output directory: {target}')
            with tempfile.TemporaryDirectory(dir=target.parent) as temp:
                stage = Path(temp) / 'pet'
                stage.mkdir()
                write_atlas(stage, data, clips)
                write_previews(stage, clips, data['animations']['walk']['facing'])
                verify(stage / 'pet.boxpet.zip')
                stage.rename(target)
    except (OSError, KeyError, TypeError, ValueError, zipfile.BadZipFile) as error:
        print(f'Box-pet: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
