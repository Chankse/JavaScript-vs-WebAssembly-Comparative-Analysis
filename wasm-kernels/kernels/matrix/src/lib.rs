use wasm_bindgen::prelude::*;
use std::cell::RefCell;

thread_local! {
    static N: RefCell<usize> = RefCell::new(0);
    static A: RefCell<Vec<f32>> = RefCell::new(Vec::new());
    static B: RefCell<Vec<f32>> = RefCell::new(Vec::new());
    static C: RefCell<Vec<f32>> = RefCell::new(Vec::new());
}

#[wasm_bindgen]
pub fn init(n: usize) {
    N.with(|nn| *nn.borrow_mut() = n);
    A.with(|a| *a.borrow_mut() = vec![0.0; n*n]);
    B.with(|b| *b.borrow_mut() = vec![0.0; n*n]);
    C.with(|c| *c.borrow_mut() = vec![0.0; n*n]);
}

#[wasm_bindgen]
pub fn set_a(ptr: *const f32, len: usize) {
    A.with(|a| {
        let mut v = a.borrow_mut();
        unsafe { v[..len].copy_from_slice(std::slice::from_raw_parts(ptr, len)) }
    });
}

#[wasm_bindgen]
pub fn set_b(ptr: *const f32, len: usize) {
    B.with(|b| {
        let mut v = b.borrow_mut();
        unsafe { v[..len].copy_from_slice(std::slice::from_raw_parts(ptr, len)) }
    });
}

#[wasm_bindgen]
pub fn clear_c() {
    C.with(|c| {
        let v = &mut *c.borrow_mut();
        for x in v.iter_mut() { *x = 0.0; }
    });
}

#[wasm_bindgen]
pub fn multiply() {
    N.with(|nn| {
        let n = *nn.borrow();
        A.with(|a| B.with(|b| C.with(|c| {
            let a = a.borrow();
            let b = b.borrow();
            let c = &mut *c.borrow_mut();
            for i in 0..n {
                let ioff = i*n;
                for k in 0..n {
                    let aik = a[ioff + k];
                    let koff = k*n;
                    for j in 0..n {
                        c[ioff + j] += aik * b[koff + j];
                    }
                }
            }
        })));
    });
}

#[wasm_bindgen]
pub fn c_ptr() -> *const f32 {
    C.with(|c| c.borrow().as_ptr())
}

#[wasm_bindgen]
pub fn c_len() -> usize {
    C.with(|c| c.borrow().len())
}
