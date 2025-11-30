import os, glob
import pandas as pd
import matplotlib.pyplot as plt

RAW_DIR = 'results/raw/rendering'
FIG_DIR = 'results/figures/rendering'
os.makedirs(FIG_DIR, exist_ok=True)

# 1) Load all CSVs
files = glob.glob(os.path.join(RAW_DIR, '*.csv'))
dfs = []
for f in files:
    try:
        df = pd.read_csv(f)
        df['source_file'] = os.path.basename(f)
        dfs.append(df)
    except Exception as e:
        print('Skip', f, e)

if not dfs:
    raise SystemExit("No CSV files found in results/raw/rendering")

df = pd.concat(dfs, ignore_index=True)

# Normalize columns (handle missing computeIntensity col gracefully)
if 'computeIntensity' not in df.columns:
    df['computeIntensity'] = 0

# 2) Round/clean basic numeric columns
for col in ['startup','frame_mean','frame_p95','step_mean','step_p95','particles','computeIntensity','duration']:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# 3) Aggregate by app, browser, particles, intensity
group_cols = ['app','browser','particles','computeIntensity']
agg = df.groupby(group_cols).agg({
    'startup':'mean',
    'frame_mean':'mean',
    'frame_p95':'mean',
    'step_mean':'mean',
    'step_p95':'mean',
    'duration':'mean'
}).reset_index()

# 4) Pivot for JS vs WASM comparison
def split_app(name):
    return agg[agg['app'] == name].copy()

js = split_app('js-rendering')
wasm = split_app('wasm-rendering')

# merge on shared keys except app
keys = ['browser','particles','computeIntensity']
merged = pd.merge(js, wasm, on=keys, suffixes=('_js','_wasm'))

# 5) Compute speedup ratios (JS time / WASM time)
merged['step_speedup'] = merged['step_mean_js'] / merged['step_mean_wasm']

# 6) Save tidy tables
agg.to_csv(os.path.join(FIG_DIR, 'rendering_agg.csv'), index=False)
merged.to_csv(os.path.join(FIG_DIR, 'rendering_js_vs_wasm.csv'), index=False)

# 7) Make charts (simple academic styles)

# Chart A: Step time (ms) vs particles, grouped by tech (intensity = 0 & 5 separately)
for intensity in sorted(merged['computeIntensity'].unique()):
    sub = merged[merged['computeIntensity'] == intensity].sort_values('particles')
    if sub.empty:
        continue
    plt.figure(figsize=(6,4))
    plt.plot(sub['particles'], sub['step_mean_js'], marker='o', label='JS')
    plt.plot(sub['particles'], sub['step_mean_wasm'], marker='o', label='WASM')
    plt.xlabel('Particles')
    plt.ylabel('Step time (ms)')
    plt.title(f'Rendering Compute Step Time (intensity={intensity})')
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, f'step_time_particles_int{intensity}.png'), dpi=300)
    plt.close()

# Chart B: Speedup ratio vs particles (intensity = 0 & 5)
for intensity in sorted(merged['computeIntensity'].unique()):
    sub = merged[merged['computeIntensity'] == intensity].sort_values('particles')
    if sub.empty:
        continue
    plt.figure(figsize=(6,4))
    plt.plot(sub['particles'], sub['step_speedup'], marker='o')
    plt.xlabel('Particles')
    plt.ylabel('Speedup (JS / WASM)')
    plt.title(f'Speedup vs Particles (intensity={intensity})')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, f'speedup_particles_int{intensity}.png'), dpi=300)
    plt.close()

# Chart C (optional): Startup time JS vs WASM as bars at intensity=0 (first particles level)
try:
    s0 = merged[merged['computeIntensity']==0].sort_values('particles')
    if not s0.empty:
        plt.figure(figsize=(6,4))
        plt.bar(s0['particles']-50, s0['startup_js'], width=100, label='JS')
        plt.bar(s0['particles']+50, s0['startup_wasm'], width=100, label='WASM')
        plt.xlabel('Particles')
        plt.ylabel('Startup (ms)')
        plt.title('Startup Time: JS vs WASM (intensity=0)')
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, f'startup_bars_int0.png'), dpi=300)
        plt.close()
except Exception as e:
    print('Startup chart skipped:', e)

# ========================================
# ENHANCED STARTUP CHARTS (Result 1)
# ========================================

# Chart D1: Combined Startup Chart - Chromium vs Firefox (dual subplot)
try:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Left subplot: Chromium
    chromium_data = merged[merged['browser'] == 'chromium'].sort_values('particles')
    if not chromium_data.empty:
        particles = sorted(chromium_data['particles'].unique())
        x_pos = range(len(particles))
        width = 0.2

        int0 = chromium_data[chromium_data['computeIntensity'] == 0].sort_values('particles')
        int5 = chromium_data[chromium_data['computeIntensity'] == 5].sort_values('particles')

        ax1.bar([x - 1.5*width for x in x_pos], int0['startup_js'], width,
               label='JS (intensity=0)', color='#3498db', alpha=0.8)
        ax1.bar([x - 0.5*width for x in x_pos], int0['startup_wasm'], width,
               label='WASM (intensity=0)', color='#e74c3c', alpha=0.8)
        ax1.bar([x + 0.5*width for x in x_pos], int5['startup_js'], width,
               label='JS (intensity=5)', color='#3498db', alpha=0.5, hatch='//')
        ax1.bar([x + 1.5*width for x in x_pos], int5['startup_wasm'], width,
               label='WASM (intensity=5)', color='#e74c3c', alpha=0.5, hatch='//')

        ax1.set_xlabel('Particle Count', fontsize=11)
        ax1.set_ylabel('Startup Time (ms)', fontsize=11)
        ax1.set_title('Chromium', fontsize=12, fontweight='bold')
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(particles)
        ax1.legend(loc='best', fontsize=8)
        ax1.grid(axis='y', alpha=0.3, linestyle='--')

    # Right subplot: Firefox
    firefox_data = merged[merged['browser'] == 'firefox'].sort_values('particles')
    if not firefox_data.empty:
        particles = sorted(firefox_data['particles'].unique())
        x_pos = range(len(particles))
        width = 0.2

        int0 = firefox_data[firefox_data['computeIntensity'] == 0].sort_values('particles')
        int5 = firefox_data[firefox_data['computeIntensity'] == 5].sort_values('particles')

        ax2.bar([x - 1.5*width for x in x_pos], int0['startup_js'], width,
               label='JS (intensity=0)', color='#3498db', alpha=0.8)
        ax2.bar([x - 0.5*width for x in x_pos], int0['startup_wasm'], width,
               label='WASM (intensity=0)', color='#e74c3c', alpha=0.8)
        ax2.bar([x + 0.5*width for x in x_pos], int5['startup_js'], width,
               label='JS (intensity=5)', color='#3498db', alpha=0.5, hatch='//')
        ax2.bar([x + 1.5*width for x in x_pos], int5['startup_wasm'], width,
               label='WASM (intensity=5)', color='#e74c3c', alpha=0.5, hatch='//')

        ax2.set_xlabel('Particle Count', fontsize=11)
        ax2.set_ylabel('Startup Time (ms)', fontsize=11)
        ax2.set_title('Firefox', fontsize=12, fontweight='bold')
        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(particles)
        ax2.legend(loc='best', fontsize=8)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')

    fig.suptitle('Startup Time: JavaScript vs WebAssembly', fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, 'startup_browsers_comparison.png'), dpi=300, bbox_inches='tight')
    plt.close()
    print('[OK] Generated: startup_browsers_comparison.png')
except Exception as e:
    print(f'Combined startup chart failed: {e}')

# Chart D2: Startup Difference (JS - WASM) to show similarity
try:
    # Calculate difference for both browsers and intensities
    merged['startup_diff'] = merged['startup_js'] - merged['startup_wasm']

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Chromium subplot
    chromium_data = merged[merged['browser'] == 'chromium'].sort_values('particles')
    if not chromium_data.empty:
        for intensity in [0, 5]:
            data = chromium_data[chromium_data['computeIntensity'] == intensity]
            marker = 'o' if intensity == 0 else 's'
            linestyle = '-' if intensity == 0 else '--'
            ax1.plot(data['particles'], data['startup_diff'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    label=f'Intensity={intensity}')

        ax1.axhline(y=0, color='gray', linestyle='-', linewidth=0.8, alpha=0.5)
        ax1.set_xlabel('Particle Count', fontsize=11)
        ax1.set_ylabel('Startup Difference (JS - WASM) [ms]', fontsize=11)
        ax1.set_title('Chromium', fontsize=12, fontweight='bold')
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3, linestyle='--')

    # Firefox subplot
    firefox_data = merged[merged['browser'] == 'firefox'].sort_values('particles')
    if not firefox_data.empty:
        for intensity in [0, 5]:
            data = firefox_data[firefox_data['computeIntensity'] == intensity]
            marker = 'o' if intensity == 0 else 's'
            linestyle = '-' if intensity == 0 else '--'
            ax2.plot(data['particles'], data['startup_diff'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    label=f'Intensity={intensity}')

        ax2.axhline(y=0, color='gray', linestyle='-', linewidth=0.8, alpha=0.5)
        ax2.set_xlabel('Particle Count', fontsize=11)
        ax2.set_ylabel('Startup Difference (JS - WASM) [ms]', fontsize=11)
        ax2.set_title('Firefox', fontsize=12, fontweight='bold')
        ax2.legend(loc='best')
        ax2.grid(True, alpha=0.3, linestyle='--')

    fig.suptitle('Startup Time Difference: JS vs WASM\n(Values near 0 indicate similar performance)',
                 fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, 'startup_difference.png'), dpi=300, bbox_inches='tight')
    plt.close()
    print('[OK] Generated: startup_difference.png')
except Exception as e:
    print(f'Startup difference chart failed: {e}')

# ========================================
# STEP TIME CHARTS (Result 2) - Mean + P95
# ========================================

# Chart E1: Chromium Step Time - Mean (JS vs WASM, both intensities)
try:
    chromium_data = merged[merged['browser'] == 'chromium'].sort_values('particles')
    if not chromium_data.empty:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # Left subplot: Mean step time
        for intensity in [0, 5]:
            data = chromium_data[chromium_data['computeIntensity'] == intensity]
            marker = 'o' if intensity == 0 else 's'
            linestyle = '-' if intensity == 0 else '--'
            ax1.plot(data['particles'], data['step_mean_js'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    color='#3498db', label=f'JS (intensity={intensity})')
            ax1.plot(data['particles'], data['step_mean_wasm'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    color='#e74c3c', label=f'WASM (intensity={intensity})')

        ax1.set_xlabel('Particle Count', fontsize=11)
        ax1.set_ylabel('Mean Step Time (ms)', fontsize=11)
        ax1.set_title('Mean Step Time', fontsize=12, fontweight='bold')
        ax1.legend(loc='best', fontsize=9)
        ax1.grid(True, alpha=0.3, linestyle='--')

        # Right subplot: P95 step time
        for intensity in [0, 5]:
            data = chromium_data[chromium_data['computeIntensity'] == intensity]
            marker = 'o' if intensity == 0 else 's'
            linestyle = '-' if intensity == 0 else '--'
            ax2.plot(data['particles'], data['step_p95_js'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    color='#3498db', label=f'JS (intensity={intensity})')
            ax2.plot(data['particles'], data['step_p95_wasm'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    color='#e74c3c', label=f'WASM (intensity={intensity})')

        ax2.set_xlabel('Particle Count', fontsize=11)
        ax2.set_ylabel('P95 Step Time (ms)', fontsize=11)
        ax2.set_title('P95 Step Time (Tail Latency)', fontsize=12, fontweight='bold')
        ax2.legend(loc='best', fontsize=9)
        ax2.grid(True, alpha=0.3, linestyle='--')

        fig.suptitle('Compute Step Time: JavaScript vs WebAssembly - Chromium',
                     fontsize=13, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, 'step_time_chromium_mean_p95.png'), dpi=300, bbox_inches='tight')
        plt.close()
        print('[OK] Generated: step_time_chromium_mean_p95.png')
except Exception as e:
    print(f'Chromium step time chart failed: {e}')

# Chart E2: Firefox Step Time - Mean + P95 (JS vs WASM, both intensities)
try:
    firefox_data = merged[merged['browser'] == 'firefox'].sort_values('particles')
    if not firefox_data.empty:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # Left subplot: Mean step time
        for intensity in [0, 5]:
            data = firefox_data[firefox_data['computeIntensity'] == intensity]
            marker = 'o' if intensity == 0 else 's'
            linestyle = '-' if intensity == 0 else '--'
            ax1.plot(data['particles'], data['step_mean_js'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    color='#3498db', label=f'JS (intensity={intensity})')
            ax1.plot(data['particles'], data['step_mean_wasm'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    color='#e74c3c', label=f'WASM (intensity={intensity})')

        ax1.set_xlabel('Particle Count', fontsize=11)
        ax1.set_ylabel('Mean Step Time (ms)', fontsize=11)
        ax1.set_title('Mean Step Time', fontsize=12, fontweight='bold')
        ax1.legend(loc='best', fontsize=9)
        ax1.grid(True, alpha=0.3, linestyle='--')

        # Right subplot: P95 step time
        for intensity in [0, 5]:
            data = firefox_data[firefox_data['computeIntensity'] == intensity]
            marker = 'o' if intensity == 0 else 's'
            linestyle = '-' if intensity == 0 else '--'
            ax2.plot(data['particles'], data['step_p95_js'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    color='#3498db', label=f'JS (intensity={intensity})')
            ax2.plot(data['particles'], data['step_p95_wasm'],
                    marker=marker, linestyle=linestyle, linewidth=2,
                    color='#e74c3c', label=f'WASM (intensity={intensity})')

        ax2.set_xlabel('Particle Count', fontsize=11)
        ax2.set_ylabel('P95 Step Time (ms)', fontsize=11)
        ax2.set_title('P95 Step Time (Tail Latency)', fontsize=12, fontweight='bold')
        ax2.legend(loc='best', fontsize=9)
        ax2.grid(True, alpha=0.3, linestyle='--')

        fig.suptitle('Compute Step Time: JavaScript vs WebAssembly - Firefox',
                     fontsize=13, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, 'step_time_firefox_mean_p95.png'), dpi=300, bbox_inches='tight')
        plt.close()
        print('[OK] Generated: step_time_firefox_mean_p95.png')
except Exception as e:
    print(f'Firefox step time chart failed: {e}')

# Chart E3: Step Time Comparison - Intensity Impact (Chromium only, cleaner view)
try:
    chromium_data = merged[merged['browser'] == 'chromium'].sort_values('particles')
    if not chromium_data.empty:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # Left: Intensity=0 (rendering-bound)
        int0 = chromium_data[chromium_data['computeIntensity'] == 0]
        ax1.plot(int0['particles'], int0['step_mean_js'],
                marker='o', linestyle='-', linewidth=2, color='#3498db', label='JS Mean')
        ax1.plot(int0['particles'], int0['step_mean_wasm'],
                marker='o', linestyle='-', linewidth=2, color='#e74c3c', label='WASM Mean')
        ax1.plot(int0['particles'], int0['step_p95_js'],
                marker='s', linestyle='--', linewidth=1.5, color='#3498db', alpha=0.6, label='JS P95')
        ax1.plot(int0['particles'], int0['step_p95_wasm'],
                marker='s', linestyle='--', linewidth=1.5, color='#e74c3c', alpha=0.6, label='WASM P95')

        ax1.set_xlabel('Particle Count', fontsize=11)
        ax1.set_ylabel('Step Time (ms)', fontsize=11)
        ax1.set_title('Intensity=0 (Rendering-Bound)', fontsize=12, fontweight='bold')
        ax1.legend(loc='best', fontsize=9)
        ax1.grid(True, alpha=0.3, linestyle='--')

        # Right: Intensity=5 (compute-bound)
        int5 = chromium_data[chromium_data['computeIntensity'] == 5]
        ax2.plot(int5['particles'], int5['step_mean_js'],
                marker='o', linestyle='-', linewidth=2, color='#3498db', label='JS Mean')
        ax2.plot(int5['particles'], int5['step_mean_wasm'],
                marker='o', linestyle='-', linewidth=2, color='#e74c3c', label='WASM Mean')
        ax2.plot(int5['particles'], int5['step_p95_js'],
                marker='s', linestyle='--', linewidth=1.5, color='#3498db', alpha=0.6, label='JS P95')
        ax2.plot(int5['particles'], int5['step_p95_wasm'],
                marker='s', linestyle='--', linewidth=1.5, color='#e74c3c', alpha=0.6, label='WASM P95')

        ax2.set_xlabel('Particle Count', fontsize=11)
        ax2.set_ylabel('Step Time (ms)', fontsize=11)
        ax2.set_title('Intensity=5 (Compute-Bound)', fontsize=12, fontweight='bold')
        ax2.legend(loc='best', fontsize=9)
        ax2.grid(True, alpha=0.3, linestyle='--')

        fig.suptitle('Step Time by Compute Intensity - Chromium',
                     fontsize=13, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, 'step_time_intensity_comparison.png'), dpi=300, bbox_inches='tight')
        plt.close()
        print('[OK] Generated: step_time_intensity_comparison.png')
except Exception as e:
    print(f'Step time intensity comparison chart failed: {e}')

# ========================================
# FPS CHARTS (Result 3) - Average FPS + Frame-time P95
# ========================================

# Calculate FPS from frame times (FPS = 1000 / frame_time_ms)
merged['fps_js'] = 1000 / merged['frame_mean_js']
merged['fps_wasm'] = 1000 / merged['frame_mean_wasm']

# Chart F1: Average FPS - Chromium only, both intensities
try:
    chromium_data = merged[merged['browser'] == 'chromium'].sort_values('particles')
    if not chromium_data.empty:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # Left subplot: Intensity=0 (rendering-bound)
        int0 = chromium_data[chromium_data['computeIntensity'] == 0]
        ax1.plot(int0['particles'], int0['fps_js'],
                marker='o', linestyle='-', linewidth=2, color='#3498db', label='JavaScript')
        ax1.plot(int0['particles'], int0['fps_wasm'],
                marker='o', linestyle='-', linewidth=2, color='#e74c3c', label='WebAssembly')
        ax1.axhline(y=60, color='gray', linestyle='--', linewidth=1, alpha=0.5, label='60 FPS Target')

        ax1.set_xlabel('Particle Count', fontsize=11)
        ax1.set_ylabel('Average FPS', fontsize=11)
        ax1.set_title('Intensity=0 (Rendering-Bound)', fontsize=12, fontweight='bold')
        ax1.legend(loc='best', fontsize=9)
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.set_ylim([0, 70])

        # Right subplot: Intensity=5 (compute-bound)
        int5 = chromium_data[chromium_data['computeIntensity'] == 5]
        ax2.plot(int5['particles'], int5['fps_js'],
                marker='o', linestyle='-', linewidth=2, color='#3498db', label='JavaScript')
        ax2.plot(int5['particles'], int5['fps_wasm'],
                marker='o', linestyle='-', linewidth=2, color='#e74c3c', label='WebAssembly')
        ax2.axhline(y=60, color='gray', linestyle='--', linewidth=1, alpha=0.5, label='60 FPS Target')

        ax2.set_xlabel('Particle Count', fontsize=11)
        ax2.set_ylabel('Average FPS', fontsize=11)
        ax2.set_title('Intensity=5 (Compute-Bound)', fontsize=12, fontweight='bold')
        ax2.legend(loc='best', fontsize=9)
        ax2.grid(True, alpha=0.3, linestyle='--')
        ax2.set_ylim([0, 70])

        fig.suptitle('Average FPS: JavaScript vs WebAssembly - Chromium',
                     fontsize=13, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, 'fps_chromium_comparison.png'), dpi=300, bbox_inches='tight')
        plt.close()
        print('[OK] Generated: fps_chromium_comparison.png')
except Exception as e:
    print(f'FPS chart failed: {e}')

# Chart F2: Frame-time P95 - Chromium only, both intensities
try:
    chromium_data = merged[merged['browser'] == 'chromium'].sort_values('particles')
    if not chromium_data.empty:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # Left subplot: Intensity=0 (rendering-bound)
        int0 = chromium_data[chromium_data['computeIntensity'] == 0]
        ax1.plot(int0['particles'], int0['frame_p95_js'],
                marker='o', linestyle='-', linewidth=2, color='#3498db', label='JavaScript')
        ax1.plot(int0['particles'], int0['frame_p95_wasm'],
                marker='o', linestyle='-', linewidth=2, color='#e74c3c', label='WebAssembly')
        ax1.axhline(y=16.67, color='gray', linestyle='--', linewidth=1, alpha=0.5, label='60 FPS Threshold (16.67ms)')

        ax1.set_xlabel('Particle Count', fontsize=11)
        ax1.set_ylabel('P95 Frame Time (ms)', fontsize=11)
        ax1.set_title('Intensity=0 (Rendering-Bound)', fontsize=12, fontweight='bold')
        ax1.legend(loc='best', fontsize=9)
        ax1.grid(True, alpha=0.3, linestyle='--')

        # Right subplot: Intensity=5 (compute-bound)
        int5 = chromium_data[chromium_data['computeIntensity'] == 5]
        ax2.plot(int5['particles'], int5['frame_p95_js'],
                marker='o', linestyle='-', linewidth=2, color='#3498db', label='JavaScript')
        ax2.plot(int5['particles'], int5['frame_p95_wasm'],
                marker='o', linestyle='-', linewidth=2, color='#e74c3c', label='WebAssembly')
        ax2.axhline(y=16.67, color='gray', linestyle='--', linewidth=1, alpha=0.5, label='60 FPS Threshold (16.67ms)')

        ax2.set_xlabel('Particle Count', fontsize=11)
        ax2.set_ylabel('P95 Frame Time (ms)', fontsize=11)
        ax2.set_title('Intensity=5 (Compute-Bound)', fontsize=12, fontweight='bold')
        ax2.legend(loc='best', fontsize=9)
        ax2.grid(True, alpha=0.3, linestyle='--')

        fig.suptitle('Frame-time Variance (P95): JavaScript vs WebAssembly - Chromium',
                     fontsize=13, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, 'frametime_p95_chromium_comparison.png'), dpi=300, bbox_inches='tight')
        plt.close()
        print('[OK] Generated: frametime_p95_chromium_comparison.png')
except Exception as e:
    print(f'Frame-time P95 chart failed: {e}')

# ========================================
# MEMORY USAGE CHARTS (Result 4) - WASM Linear Memory
# ========================================

# Load memory data from JSON files
try:
    import json

    memory_data = []
    json_files = glob.glob(os.path.join(RAW_DIR, '*2025-11-25*.json'))

    for json_file in json_files:
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
                meta = data.get('meta', {})
                samples = data.get('results', {}).get('memorySamples', [])

                if samples and meta.get('app') == 'wasm-rendering':
                    for sample in samples:
                        memory_data.append({
                            'particles': meta.get('particles'),
                            'computeIntensity': meta.get('computeIntensity'),
                            'browser': meta.get('browser'),
                            'timestamp': sample.get('timestamp'),
                            'wasmLinearMemory': sample.get('wasmLinearMemory')
                        })
        except Exception as e:
            print(f'Skipping JSON file {json_file}: {e}')

    if memory_data:
        mem_df = pd.DataFrame(memory_data)

        # Chart G1: WASM Memory Allocation by Particle Count
        try:
            # Calculate average memory per configuration
            mem_agg = mem_df.groupby(['particles', 'computeIntensity']).agg({
                'wasmLinearMemory': ['mean', 'std']
            }).reset_index()
            mem_agg.columns = ['particles', 'computeIntensity', 'memory_mean', 'memory_std']
            mem_agg['memory_mb'] = mem_agg['memory_mean'] / (1024 * 1024)

            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

            # Left subplot: Bar chart of memory by particle count
            int0 = mem_agg[mem_agg['computeIntensity'] == 0].sort_values('particles')
            int5 = mem_agg[mem_agg['computeIntensity'] == 5].sort_values('particles')

            particles = sorted(mem_agg['particles'].unique())
            x_pos = range(len(particles))
            width = 0.35

            ax1.bar([x - width/2 for x in x_pos], int0['memory_mb'], width,
                   label='Intensity=0', color='#9b59b6', alpha=0.8)
            ax1.bar([x + width/2 for x in x_pos], int5['memory_mb'], width,
                   label='Intensity=5', color='#9b59b6', alpha=0.5, hatch='//')

            ax1.set_xlabel('Particle Count', fontsize=11)
            ax1.set_ylabel('WASM Linear Memory (MB)', fontsize=11)
            ax1.set_title('Average Memory Allocation', fontsize=12, fontweight='bold')
            ax1.set_xticks(x_pos)
            ax1.set_xticklabels(particles)
            ax1.legend(loc='best', fontsize=9)
            ax1.grid(axis='y', alpha=0.3, linestyle='--')

            # Right subplot: Memory values table
            ax2.axis('tight')
            ax2.axis('off')

            table_data = []
            table_data.append(['Particles', 'Intensity=0', 'Intensity=5'])
            for p in particles:
                i0_val = int0[int0['particles'] == p]['memory_mb'].values
                i5_val = int5[int5['particles'] == p]['memory_mb'].values
                i0_str = f"{i0_val[0]:.2f} MB" if len(i0_val) > 0 else 'N/A'
                i5_str = f"{i5_val[0]:.2f} MB" if len(i5_val) > 0 else 'N/A'
                table_data.append([str(p), i0_str, i5_str])

            table = ax2.table(cellText=table_data, cellLoc='center', loc='center',
                            bbox=[0.1, 0.2, 0.8, 0.6])
            table.auto_set_font_size(False)
            table.set_fontsize(10)
            table.scale(1, 2)

            # Style header row
            for i in range(3):
                table[(0, i)].set_facecolor('#9b59b6')
                table[(0, i)].set_text_props(weight='bold', color='white')

            ax2.set_title('Memory Allocation Summary', fontsize=12, fontweight='bold', pad=20)

            fig.suptitle('WASM Linear Memory Usage - Chromium', fontsize=13, fontweight='bold')
            plt.tight_layout()
            plt.savefig(os.path.join(FIG_DIR, 'memory_wasm_allocation.png'), dpi=300, bbox_inches='tight')
            plt.close()
            print('[OK] Generated: memory_wasm_allocation.png')
        except Exception as e:
            print(f'Memory allocation chart failed: {e}')

        # Chart G2: Memory Stability Over Time (showing zero variance)
        try:
            fig, axes = plt.subplots(2, 2, figsize=(14, 10))
            axes = axes.flatten()

            particles_list = sorted(mem_df['particles'].unique())

            for idx, p in enumerate(particles_list):
                if idx >= 4:
                    break

                ax = axes[idx]

                # Plot both intensities for this particle count
                for intensity in [0, 5]:
                    data = mem_df[(mem_df['particles'] == p) & (mem_df['computeIntensity'] == intensity)]
                    if not data.empty:
                        data = data.sort_values('timestamp')
                        time_sec = data['timestamp'] / 1000  # Convert to seconds
                        memory_mb = data['wasmLinearMemory'] / (1024 * 1024)

                        linestyle = '-' if intensity == 0 else '--'
                        marker = 'o' if intensity == 0 else 's'
                        ax.plot(time_sec, memory_mb, marker=marker, linestyle=linestyle,
                               linewidth=2, markersize=4, label=f'Intensity={intensity}')

                ax.set_xlabel('Time (seconds)', fontsize=10)
                ax.set_ylabel('Memory (MB)', fontsize=10)
                ax.set_title(f'{p} Particles', fontsize=11, fontweight='bold')
                ax.legend(loc='best', fontsize=8)
                ax.grid(True, alpha=0.3, linestyle='--')

                # Set y-axis to show small variations clearly
                if not data.empty:
                    y_mean = memory_mb.mean()
                    ax.set_ylim([y_mean - 0.05, y_mean + 0.05])

            fig.suptitle('WASM Memory Stability Over Time (30s runs) - Chromium',
                        fontsize=13, fontweight='bold')
            plt.tight_layout()
            plt.savefig(os.path.join(FIG_DIR, 'memory_wasm_stability.png'), dpi=300, bbox_inches='tight')
            plt.close()
            print('[OK] Generated: memory_wasm_stability.png')
        except Exception as e:
            print(f'Memory stability chart failed: {e}')

    else:
        print('[SKIP] No memory data found in JSON files')

except Exception as e:
    print(f'Memory charts section failed: {e}')

print('\n' + '='*60)
print('Saved tables and figures to', FIG_DIR)
print('='*60)
