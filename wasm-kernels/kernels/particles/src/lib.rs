use wasm_bindgen::prelude::*;
use std::cell::RefCell;

/// Particle radius for bounds checking
const RADIUS: f32 = 2.0;

thread_local! {
    static POSITIONS: RefCell<Vec<f32>> = RefCell::new(Vec::new());
    static VELOCITIES: RefCell<Vec<f32>> = RefCell::new(Vec::new());
    static WIDTH: RefCell<f32> = RefCell::new(0.0);
    static HEIGHT: RefCell<f32> = RefCell::new(0.0);
    static INTENSITY: RefCell<u32> = RefCell::new(0);
}

/// Initialize the particle system with given dimensions.
/// Initial positions and velocities should be set via set_initial_positions/velocities.
#[wasm_bindgen]
pub fn init(n: usize, w: f32, h: f32) {
    WIDTH.with(|width| *width.borrow_mut() = w);
    HEIGHT.with(|height| *height.borrow_mut() = h);

    // Pre-allocate vectors with correct capacity
    POSITIONS.with(|pos| {
        let mut p = pos.borrow_mut();
        p.clear();
        p.reserve(n * 2);
    });
    VELOCITIES.with(|vel| {
        let mut v = vel.borrow_mut();
        v.clear();
        v.reserve(n * 2);
    });
}

/// Update canvas dimensions (for window resize events).
#[wasm_bindgen]
pub fn set_dimensions(w: f32, h: f32) {
    WIDTH.with(|width| *width.borrow_mut() = w);
    HEIGHT.with(|height| *height.borrow_mut() = h);
}

/// Set compute intensity for controlled workload scaling.
#[wasm_bindgen]
pub fn set_intensity(intensity: u32) {
    INTENSITY.with(|i| *i.borrow_mut() = intensity);
}

/// Set initial positions from JS-provided array (deterministic initialization).
/// Expected format: [x0, y0, x1, y1, ..., xn, yn]
#[wasm_bindgen]
pub fn set_initial_positions(positions: &[f32]) {
    POSITIONS.with(|pos| {
        let mut p = pos.borrow_mut();
        p.clear();
        p.extend_from_slice(positions);
    });
}

/// Set initial velocities from JS-provided array (deterministic initialization).
/// Expected format: [vx0, vy0, vx1, vy1, ..., vxn, vyn]
#[wasm_bindgen]
pub fn set_initial_velocities(velocities: &[f32]) {
    VELOCITIES.with(|vel| {
        let mut v = vel.borrow_mut();
        v.clear();
        v.extend_from_slice(velocities);
    });
}

/// Update particle positions based on velocities and bounce off walls.
/// Uses delta time (dt) for frame-rate independent physics.
#[wasm_bindgen]
pub fn step(dt: f32) {
    let w = WIDTH.with(|width| *width.borrow());
    let h = HEIGHT.with(|height| *height.borrow());
    let intensity = INTENSITY.with(|i| *i.borrow());

    POSITIONS.with(|pos| {
        VELOCITIES.with(|vel| {
            let mut p = pos.borrow_mut();
            let mut v = vel.borrow_mut();

            let n = p.len() / 2;
            for i in 0..n {
                let ix = i * 2;
                let iy = ix + 1;

                // Update positions using delta time
                p[ix] += v[ix] * dt;
                p[iy] += v[iy] * dt;

                // Extra compute knob (same as JS)
                let mut acc: f32 = 0.0;
                for _ in 0..intensity {
                    // Cheap stable math to scale CPU work
                    acc += ((p[ix] * 1.000001) + (p[iy] * 1.000003)) % 7.0;
                }

                // Bounce off walls with proper clamping
                if p[ix] < RADIUS {
                    p[ix] = RADIUS;
                    v[ix] = -v[ix];
                } else if p[ix] > w - RADIUS {
                    p[ix] = w - RADIUS;
                    v[ix] = -v[ix];
                }

                if p[iy] < RADIUS {
                    p[iy] = RADIUS;
                    v[iy] = -v[iy];
                } else if p[iy] > h - RADIUS {
                    p[iy] = h - RADIUS;
                    v[iy] = -v[iy];
                }
            }
        });
    });
}

/// Get pointer to positions array for zero-copy access from JS.
#[wasm_bindgen]
pub fn positions_ptr() -> *const f32 {
    POSITIONS.with(|pos| {
        pos.borrow().as_ptr()
    })
}

/// Get length of positions array.
#[wasm_bindgen]
pub fn positions_len() -> usize {
    POSITIONS.with(|pos| {
        pos.borrow().len()
    })
}
