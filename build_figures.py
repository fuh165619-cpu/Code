"""Throwaway: build figures for the final presentation."""
import os
import sys

sys.path.insert(0, 'code')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

import constants
import map_loader
import simulation
from simulation import visible_mask_at, clear_caches, apply_one

OUT = os.path.join('output', 'slides')
os.makedirs(OUT, exist_ok=True)

WALL = '#2F3437'
FLOOR = '#F7F3EA'
VISIBLE = '#F2C14E'
GRID = '#D9D2C3'
INK = '#1F2933'
TEAL = '#0E7C86'
GRAY = '#8A8F98'
RED = '#C0392B'
BLUE = '#2B6CB0'

plt.rcParams.update({
    'font.family': 'Segoe UI',
    'font.size': 11,
    'text.color': INK,
    'axes.edgecolor': '#B9B2A3',
    'savefig.facecolor': 'white',
})


def set_map(rows):
    # 用项目自己的解析器，保证 map1[x][y] 的方向和搜索代码一致
    text = '\n'.join(rows) if isinstance(rows, (list, tuple)) else rows
    map1, _ = map_loader.parse_map_text(text)
    map_loader.apply_map(map1)
    return map1


def draw_map(ax, map1, visible_mask=0, los_red_mask=0, show_grid=True):
    w, h = len(map1), len(map1[0])
    for x in range(w):
        for y in range(h):
            if map1[x][y]:
                color = WALL
            elif visible_mask >> constants.idx(x, y) & 1:
                color = VISIBLE
            elif los_red_mask >> constants.idx(x, y) & 1:
                color = '#E8B4A8'
            else:
                color = FLOOR
            ax.add_patch(mpatches.Rectangle((x - 0.5, y - 0.5), 1, 1,
                                            facecolor=color, edgecolor='none'))
    if show_grid:
        for x in range(w + 1):
            ax.plot([x - 0.5, x - 0.5], [-0.5, h - 0.5], color=GRID, lw=0.6, zorder=3)
        for y in range(h + 1):
            ax.plot([-0.5, w - 0.5], [y - 0.5, y - 0.5], color=GRID, lw=0.6, zorder=3)
    ax.set_xlim(-0.5, w - 0.5)
    ax.set_ylim(h - 0.5, -0.5)
    ax.set_aspect('equal')
    ax.set_box_aspect(h / w)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def draw_guard(ax, pos, face, color=TEAL, cone=True):
    x, y = pos
    if cone:
        th1, th2 = face * 30, face * 30 + 120
        for th in (th1, th2):
            dx, dy = np.cos(np.radians(th)), np.sin(np.radians(th))
            ax.plot([x, x + dx * 3.2], [y, y + dy * 3.2], color=color, lw=1.4,
                    ls=(0, (4, 3)), alpha=0.8, zorder=6, clip_on=True)
    ax.add_patch(mpatches.Circle((x, y), 0.26, color=color, zorder=7))
    dx, dy = np.cos(np.radians(face * 30)), np.sin(np.radians(face * 30))
    ax.annotate('', xy=(x + dx * 0.62, y + dy * 0.62), xytext=(x, y),
                arrowprops=dict(arrowstyle='-|>', color='white', lw=1.2,
                                mutation_scale=10), zorder=8)


# ---------------- 1. 模型示意：1 / 2 / 3 名守卫 ----------------
def fig_model():
    rows = [
        '1111111',
        '1000001',
        '1000001',
        '1000001',
        '1000001',
        '1000001',
        '1111111',
    ]
    set_map(rows)
    map1 = constants.map1
    guard = (3, 3)
    cases = [([9], '1 guard · 120°'),
             ([9, 1], '2 guards · 240°'),
             ([9, 1, 5], '3 guards · 360°')]
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.9), dpi=200)
    for ax, (faces, title) in zip(axes, cases):
        mask = 0
        for f in faces:
            mask |= visible_mask_at(guard, f)
        # 能看到守卫、但守卫看不到的格子（危险区域）
        red = 0
        for x in range(constants.width):
            for y in range(constants.height):
                if not constants.is_open(x, y):
                    continue
                if mask >> constants.idx(x, y) & 1:
                    continue
                if not simulation.block((x, y), guard):
                    red |= 1 << constants.idx(x, y)
        draw_map(ax, map1, mask, red)
        for f in faces:
            draw_guard(ax, guard, f, color=TEAL)
        ax.set_title(title, fontsize=15, fontweight='bold', color=INK, pad=10)
    fig.text(0.5, -0.02,
             'amber = seen by a guard (cleared)   ·   red = can see a guard but is not seen (unsafe)',
             fontsize=10, color='#5B6470', ha='center')
    fig.tight_layout()
    path = os.path.join(OUT, 'fig_model.png')
    fig.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', path)


# ---------------- 2. 地图集 ----------------
def read_map(path):
    rows = []
    start = None
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            rows.append(line)
            if 'S' in line:
                start = (line.index('S'), len(rows) - 1)
    return rows, start


def fig_maps():
    cases = [
        ('code/maps/tiny.txt', 'tiny · 3×3', '1 guard · 4 steps'),
        ('code/maps/plus.txt', 'plus · 5×5', '2 guards · 4 steps'),
        ('code/maps/bench/t10_cross_bend.txt', 't10_cross_bend · 10×10', '2 guards · 9 steps'),
        ('code/maps/bench/t20_pillars.txt', 't20_pillars · 20×20', '1 guard · 47 steps'),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(12.4, 3.5), dpi=200)
    for ax, (path, title, subtitle) in zip(axes, cases):
        text = open(path, encoding='utf-8').read()
        m, start = map_loader.parse_map_text(text)
        map_loader.apply_map(m, start)
        draw_map(ax, m)
        if start:
            ax.scatter([start[0]], [start[1]], s=110, c='#2E7D32',
                       edgecolors='white', linewidths=1.2, zorder=9)
            ax.text(start[0], start[1], 'S', color='white', fontsize=7.5,
                    ha='center', va='center', zorder=10, fontweight='bold')
        ax.set_title(f'{title}\n{subtitle}', fontsize=11.5, color=INK, pad=8)
    fig.tight_layout(w_pad=1.2)
    path = os.path.join(OUT, 'fig_maps.png')
    fig.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', path)


# ---------------- 3. 性能对比 ----------------
def fig_perf():
    data = [
        ('t10_cross', 0.218, 0.677),
        ('t10_cross_bend', 1.479, 8.904),
        ('t20_cross', 0.034, 0.093),
        ('t20_cross_bend', 0.294, 1.036),
        ('t20_pillars', 10.723, 40.543),
        ('t20_ring', 0.172, 0.170),
    ]
    labels = [d[0] for d in data]
    fast = [d[1] for d in data]
    bfs = [d[2] for d in data]
    y = np.arange(len(data))[::-1]
    fig, ax = plt.subplots(figsize=(9.6, 4.2), dpi=200)
    h = 0.36
    ax.barh(y + h / 2, fast, height=h, color=TEAL, label='Fast (bitmask + pruning)')
    ax.barh(y - h / 2, bfs, height=h, color=GRAY, label='BFS (baseline)')
    ax.set_xscale('log')
    ax.set_xlim(0.008, 120)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10.5)
    ax.set_xlabel('search time (seconds, log scale)', fontsize=10.5)
    ax.grid(axis='x', color='#DDD6C8', lw=0.7)
    ax.set_axisbelow(True)
    for spine in ('top', 'right'):
        ax.spines[spine].set_visible(False)
    for yi, f, b in zip(y, fast, bfs):
        ax.text(b * 1.12, yi - h / 2, f'{b:.2f}s', va='center', fontsize=9, color='#4A5560')
        ax.text(f * 0.88, yi + h / 2, f'{f:.2f}s', va='center', ha='right',
                fontsize=9, color='white', fontweight='bold')
        if f > 0.05:
            ax.text(120, yi, f'×{b / f:.1f}', va='center', ha='right',
                    fontsize=10.5, color=TEAL, fontweight='bold')
    fig.legend(*ax.get_legend_handles_labels(), loc='lower center', ncol=2,
               frameon=False, fontsize=10.5, bbox_to_anchor=(0.52, -0.04))
    ax.set_title('Same optimal plan length, different search cost (δ = 30°)',
                 fontsize=13, color=INK, pad=10, loc='left')
    fig.tight_layout()
    path = os.path.join(OUT, 'fig_perf.png')
    fig.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', path)


# ---------------- 4. 演示帧：plus 双人 ----------------
def render_state(ax, state, mode='double'):
    if mode == 'single':
        g1, f1, cleared = state
        guards = [(g1, f1, TEAL)]
    else:
        g1, f1, g2, f2, cleared = state
        guards = [(g1, f1, '#C0392B'), (g2, f2, BLUE)]
    m = constants.map1
    draw_map(ax, m, cleared, show_grid=True)
    # 已清除的格子叠一层浅绿
    for x in range(constants.width):
        for y in range(constants.height):
            if cleared >> constants.idx(x, y) & 1 and not m[x][y]:
                ax.add_patch(mpatches.Rectangle((x - 0.5, y - 0.5), 1, 1,
                                                facecolor='#7BC96F', alpha=0.55,
                                                edgecolor='none', zorder=2))
    for gpos, gface, color in guards:
        draw_guard(ax, gpos, gface, color=color)


def fig_demo():
    import map_loader
    import search_registry
    from simulation import find_all_empty_mask
    from main import solve_single, solve_double
    import visualization

    map_loader.load_preset('plus')
    constants.delta = 1
    find_all_empty_mask()
    algo = search_registry.get('Fast')
    r = solve_single(algo, (0, 2))
    if not r['ok']:
        r = solve_double(algo, (0, 2))
        states = visualization.replay_double((0, 2), r['faces'][0], r['faces'][1], r['path'])
        mode = 'double'
    else:
        states = visualization.replay_single((0, 2), r['face'], r['path'])
        mode = 'single'
    picks = [1, len(states) - 1]
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.4), dpi=200)
    for ax, idx in zip(axes, picks):
        render_state(ax, states[idx], mode)
        ax.set_title(f'step {idx} / {len(states) - 1}', fontsize=12, color=INK, pad=8)
    fig.tight_layout()
    path = os.path.join(OUT, 'fig_demo.png')
    fig.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', path)


def fig_title():
    """深色标题页用的单守卫视野图，背景和标题页一致。"""
    rows = [
        '1111111',
        '1000001',
        '1000001',
        '1000001',
        '1000001',
        '1000001',
        '1111111',
    ]
    set_map(rows)
    map1 = constants.map1
    guard = (3, 3)
    mask = visible_mask_at(guard, 9)

    ink, floor_c, wall_c, amber = '#1F2933', '#2A3540', '#12181D', '#D9A03A'
    fig, ax = plt.subplots(figsize=(5.6, 5.6), dpi=200)
    fig.patch.set_facecolor(ink)
    ax.set_facecolor(ink)
    w, h = len(map1), len(map1[0])
    for x in range(w):
        for y in range(h):
            if map1[x][y]:
                color = wall_c
            elif mask >> constants.idx(x, y) & 1:
                color = amber
            else:
                color = floor_c
            ax.add_patch(mpatches.Rectangle((x - 0.5, y - 0.5), 1, 1,
                                            facecolor=color, edgecolor=ink, lw=1.0))
    ax.set_xlim(-0.5, w - 0.5)
    ax.set_ylim(h - 0.5, -0.5)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    # 守卫与光锥
    x, y = guard
    th1, th2 = 270, 390
    for th in (th1, th2):
        dx, dy = np.cos(np.radians(th)), np.sin(np.radians(th))
        ax.plot([x, x + dx * 3.4], [y, y + dy * 3.4], color='#F2C14E', lw=1.6,
                ls=(0, (5, 4)), alpha=0.9, clip_on=True, zorder=6)
    ax.add_patch(mpatches.Circle((x, y), 0.26, color='#F2C14E', zorder=7))
    dx, dy = np.cos(np.radians(270)), np.sin(np.radians(270))
    ax.annotate('', xy=(x + dx * 0.6, y + dy * 0.6), xytext=(x, y),
                arrowprops=dict(arrowstyle='-|>', color=ink, lw=1.2,
                                mutation_scale=10), zorder=8)
    fig.savefig(os.path.join(OUT, 'fig_title.png'), facecolor=ink,
                bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print('saved', os.path.join(OUT, 'fig_title.png'))


def fig_mask():
    """给“位掩码”那一页配一张 5×5 的可见掩码示意图。"""
    path = 'code/maps/plus.txt'
    text = open(path, encoding='utf-8').read()
    m, start = map_loader.parse_map_text(text)
    map_loader.apply_map(m, start)
    mask = visible_mask_at(start, 0)
    fig, ax = plt.subplots(figsize=(3.2, 3.2), dpi=200)
    draw_map(ax, constants.map1, mask)
    draw_guard(ax, start, 0, color=TEAL)
    fig.savefig(os.path.join(OUT, 'fig_mask.png'), bbox_inches='tight',
                facecolor='white')
    plt.close(fig)
    print('saved', os.path.join(OUT, 'fig_mask.png'))


if __name__ == '__main__':
    fig_model()
    fig_maps()
    fig_perf()
    fig_demo()
    fig_title()
    fig_mask()
