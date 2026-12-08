// SPDX-License-Identifier: Apache-2.0
//! TranscendentKernel — Primary Ontological Dodecatiad (D12/D13/D15/D27/Q19),
//! Bounded Coupled Phi (replacing legacy Phi explosion), Explicit Negative (M_-),
//! and Symmetric Operator <-> Model Reading in native Rust.

use pyo3::prelude::*;
use pyo3::types::PyDict;
use std::f64::consts::PI;
use std::fs;
use std::process::Command;

const D12_DIM: usize = 12;
const D15_DIM: usize = 15;
const D27_DIM: usize = 27;
const Q19_DIM: usize = 19;
const Q19_P1: f64 = 17.0;
const Q19_P2: f64 = 19.0;

#[inline]
fn clip(x: f64, lo: f64, hi: f64) -> f64 {
    if x.is_nan() {
        lo
    } else if x < lo {
        lo
    } else if x > hi {
        hi
    } else {
        x
    }
}

/// Exact twin-prime harmonic projection W (19 x 42), p1=17, p2=19.
/// Parity target: < 1e-12 vs. clic_tfds_adapter.py::project_q19.
pub fn project_q19_rust(d15: &[f64], d27: &[f64]) -> Vec<f64> {
    let mut concat = Vec::with_capacity(D15_DIM + D27_DIM);
    for i in 0..D15_DIM {
        concat.push(*d15.get(i).unwrap_or(&0.0));
    }
    for i in 0..D27_DIM {
        concat.push(*d27.get(i).unwrap_or(&0.0));
    }
    let total_cols = (D15_DIM + D27_DIM) as f64;
    let mut q19 = vec![0.0_f64; Q19_DIM];
    let mut sum = 0.0_f64;
    for i in 0..Q19_DIM {
        let i_norm = (i as f64) / (Q19_DIM as f64);
        let mut acc = 0.0_f64;
        for (j, &val) in concat.iter().enumerate() {
            let j_norm = (j as f64) / total_cols;
            let w = (2.0 * PI * (Q19_P1 * i_norm + Q19_P2 * j_norm)).sin();
            acc += w * val;
        }
        let mag = acc.abs();
        q19[i] = mag;
        sum += mag;
    }
    let denom = sum + 1e-10;
    for v in &mut q19 {
        *v /= denom;
    }
    q19
}

fn l1_normalize(v: &[f64]) -> Vec<f64> {
    let sum: f64 = v.iter().map(|x| x.abs()).sum::<f64>() + 1e-12;
    v.iter().map(|x| x.abs() / sum).collect()
}

fn js_divergence_norm(p: &[f64], q: &[f64]) -> f64 {
    let pn = l1_normalize(p);
    let qn = l1_normalize(q);
    let n = pn.len().min(qn.len());
    let mut kl_pm = 0.0_f64;
    let mut kl_qm = 0.0_f64;
    for i in 0..n {
        let pi = pn[i].max(1e-12);
        let qi = qn[i].max(1e-12);
        let mi = 0.5 * (pi + qi);
        kl_pm += pi * (pi / mi).ln();
        kl_qm += qi * (qi / mi).ln();
    }
    let js = 0.5 * (kl_pm + kl_qm);
    clip(js / 2.0_f64.ln(), 0.0, 1.0)
}

fn cosine_sim(a: &[f64], b: &[f64]) -> f64 {
    let n = a.len().min(b.len());
    let mut dot = 0.0_f64;
    let mut na = 0.0_f64;
    let mut nb = 0.0_f64;
    for i in 0..n {
        dot += a[i] * b[i];
        na += a[i] * a[i];
        nb += b[i] * b[i];
    }
    if na < 1e-12 || nb < 1e-12 {
        0.0
    } else {
        dot / (na.sqrt() * nb.sqrt())
    }
}

/// Expose exact Q19 twin-prime projection to Python for parity test P1 (< 1e-9).
#[pyfunction]
pub fn rust_project_q19(d15: Vec<f64>, d27: Vec<f64>) -> PyResult<Vec<f64>> {
    if d15.len() != D15_DIM || d27.len() != D27_DIM {
        return Err(pyo3::exceptions::PyValueError::new_err(format!(
            "Expected d15={} and d27={}, got {} and {}",
            D15_DIM, D27_DIM, d15.len(), d27.len()
        )));
    }
    Ok(project_q19_rust(&d15, &d27))
}

/// Primary Ontological TranscendentKernel step with bounded coupled Phi (NO Phi explosion).
/// Replaces legacy unbounded Phi multiplication with tanh-bounded coupled Phi*_MIP + cb_eval MPS + VM chassis telemetry.
#[pyfunction]
#[pyo3(signature = (
    phi_star_nats,
    cb_pr_traj,
    cb_chi_eff,
    cb_svd_entropy,
    cpu_load_frac,
    mem_used_frac,
    vram_used_frac,
    temp_celsius,
    missing_frac = 0.0,
    state_delta_norm = 0.05
))]
pub fn compute_transcendent_dodecatiad<'py>(
    py: Python<'py>,
    phi_star_nats: f64,
    cb_pr_traj: f64,
    cb_chi_eff: f64,
    cb_svd_entropy: f64,
    cpu_load_frac: f64,
    mem_used_frac: f64,
    vram_used_frac: f64,
    temp_celsius: f64,
    missing_frac: f64,
    state_delta_norm: f64,
) -> PyResult<Bound<'py, PyDict>> {
    // 1. Bounded Coupled Phi (anti-explosion guarantee: strictly finite in [0, 85] nats, norm in [0, 1])
    let phi_star_safe = clip(phi_star_nats, 0.0, 80.5);
    let pr_norm = clip(cb_pr_traj / 10.0, 0.0, 1.0);
    let chi_norm = clip(cb_chi_eff / 20.0, 0.0, 1.0);
    let svd_h = clip(cb_svd_entropy, 0.0, 1.0);
    let m_frac = clip(missing_frac, 0.0, 1.0);

    let cpu_f = clip(cpu_load_frac, 0.0, 1.0);
    let mem_f = clip(mem_used_frac, 0.0, 1.0);
    let vram_f = clip(vram_used_frac, 0.0, 1.0);
    let temp_stress = clip((temp_celsius - 35.0) / 55.0, 0.0, 1.0);

    let capacity_factor = clip(1.0 - 0.35 * cpu_f - 0.35 * mem_f - 0.30 * vram_f, 0.05, 1.0);
    let phi_coupled_nats = clip(
        phi_star_safe * (0.60 + 0.25 * pr_norm + 0.15 * chi_norm) * (0.50 + 0.50 * capacity_factor),
        0.0,
        85.0,
    );
    let phi_norm = (phi_coupled_nats / 10.0).tanh();

    // 2. Canonical Primary 12 Ontological Houses (dodecatiad_four_versions_canonical.md)
    let somatic_heat = clip(0.40 * temp_stress + 0.30 * vram_f + 0.30 * mem_f, 0.0, 1.0);
    let body_integrity = clip(1.0 - somatic_heat, 0.05, 1.0);
    let lattice_cohesion = clip(1.0 - 0.5 * temp_stress, 0.1, 1.0);

    let epsilon = clip(0.25 + 0.55 * somatic_heat + 0.20 * svd_h, 0.05, 1.0);
    let sigma = clip(0.11 + 0.89 * (1.0 - 0.5 * svd_h) * (1.0 - m_frac), 0.11, 1.0);
    let psi = clip((state_delta_norm.abs() * 10.0).tanh() * (0.5 + 0.5 * phi_norm), 0.0, 1.0);
    let maat = clip(1.0 - (phi_norm - (svd_h + 1.0 - body_integrity)).abs(), 0.1, 1.0) * lattice_cohesion;
    let free_energy = 50.0 * (somatic_heat + 0.5 * svd_h);
    let gamma = clip((-free_energy / 50.0).exp() * body_integrity, 0.05, 1.0);
    let omega = clip(0.5 * phi_norm + 0.3 * maat + 0.2 * (1.0 - svd_h), 0.0, 1.0);
    let resonance = clip((phi_norm * sigma * maat).cbrt(), 0.0, 1.0);
    let lambda = clip(resonance + 0.1 * pr_norm, 0.0, 1.0);
    let ax = clip(epsilon * (1.0 + sigma) * 0.5, 0.0, 1.0);
    let aleph = clip(phi_norm * sigma * resonance, 0.0, 1.0);
    let c_plit = clip((phi_norm - maat).abs() + 0.25 * somatic_heat, 0.0, 1.0);
    let zeta = clip(1.0 - epsilon, 0.1, 1.0);

    // D15 Borromean extension (isfet, rekh, seshet)
    let isfet = clip(1.0 - maat, 0.0, 1.0);
    let rekh = clip(0.5 * body_integrity + 0.5 * sigma, 0.0, 1.0);
    let seshet = clip(0.6 * (1.0 - m_frac) + 0.4 * omega, 0.0, 1.0);

    let d12 = vec![phi_norm, psi, sigma, epsilon, lambda, ax, c_plit, aleph, maat, omega, gamma, zeta];
    let sigma_penalty = (1.0 - sigma).abs();
    let sigma_health = (1.0 - 0.9_f64.min(sigma_penalty)).max(0.1);
    let resistance_r = 2.5 * somatic_heat;
    let r_factor = 1.0 / (1.0 + (2.0 * (resistance_r - 2.8)).exp());
    let d_hyp = 3.0 * (0.5 * svd_h + 0.5 * m_frac);
    let hyp_containment = (-0.4 * d_hyp.max(0.0)).exp();
    let sinthome = (sigma_health * r_factor * hyp_containment).clamp(0.05, 1.0);
    let mut d13 = d12.clone();
    d13.push(sinthome);
    let mut d15 = d12.clone();
    d15.extend_from_slice(&[isfet, rekh, seshet]);

    // D27 = D12 + 15D Borromean/somatic envelope
    let mut d27 = d12.clone();
    d27.extend_from_slice(&[
        isfet, rekh, seshet,
        cpu_f, mem_f, vram_f, temp_stress, capacity_factor,
        pr_norm, chi_norm, svd_h, m_frac,
        body_integrity, lattice_cohesion, resonance,
    ]);

    let q19 = project_q19_rust(&d15, &d27);

    // 3. Explicit Negative (M_-)
    let svns_t = clip((1.0 - m_frac) * (1.0 - 0.5 * svd_h) * body_integrity, 0.0, 1.0);
    let svns_i = clip(0.65 * svd_h + 0.35 * m_frac, 0.0, 1.0);
    let svns_f = clip(0.50 * somatic_heat + 0.50 * c_plit, 0.0, 1.0);
    let nsm = (svns_t + (1.0 - svns_i) + (1.0 - svns_f)) / 3.0;
    let eta_furo = clip(1.0 - nsm, 0.0, 1.0);
    let cross_version_discordance = js_divergence_norm(&d12, &d15[0..D12_DIM]);
    let negative_structuredness = clip(eta_furo * (1.0 - svd_h), 0.0, 1.0);

    let out = PyDict::new(py);
    out.set_item("phi_coupled_nats", phi_coupled_nats)?;
    out.set_item("phi_norm", phi_norm)?;
    out.set_item("d12_vec", d12)?;
    out.set_item("d13_vec", d13)?;
    out.set_item("d15_vec", d15)?;
    out.set_item("d27_vec", d27)?;
    out.set_item("q19_vec", q19)?;
    out.set_item("svns_T", svns_t)?;
    out.set_item("svns_I", svns_i)?;
    out.set_item("svns_F", svns_f)?;
    out.set_item("eta_furo", eta_furo)?;
    out.set_item("cross_version_discordance", cross_version_discordance)?;
    out.set_item("negative_structuredness", negative_structuredness)?;

    let houses = PyDict::new(py);
    houses.set_item("phi", phi_norm)?;
    houses.set_item("psi", psi)?;
    houses.set_item("sigma", sigma)?;
    houses.set_item("epsilon", epsilon)?;
    houses.set_item("lambda", lambda)?;
    houses.set_item("ax", ax)?;
    houses.set_item("c_plit", c_plit)?;
    houses.set_item("aleph", aleph)?;
    houses.set_item("maat", maat)?;
    houses.set_item("omega", omega)?;
    houses.set_item("gamma", gamma)?;
    houses.set_item("zeta", zeta)?;
    houses.set_item("sinthome", sinthome)?;
    houses.set_item("isfet", isfet)?;
    houses.set_item("rekh", rekh)?;
    houses.set_item("seshet", seshet)?;
    out.set_item("houses", houses)?;
    Ok(out)
}

/// Symmetric Operator <-> Model Reading through the SAME Dodecatiad + Q19 + Negative M_-.
#[pyfunction]
pub fn symmetric_operator_model_reading<'py>(
    py: Python<'py>,
    op_d15: Vec<f64>,
    model_d15: Vec<f64>,
    chassis_d27: Vec<f64>,
) -> PyResult<Bound<'py, PyDict>> {
    if op_d15.len() != D15_DIM || model_d15.len() != D15_DIM || chassis_d27.len() != D27_DIM {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "Expected op_d15=15, model_d15=15, chassis_d27=27",
        ));
    }
    let op_q19 = project_q19_rust(&op_d15, &chassis_d27);
    let model_q19 = project_q19_rust(&model_d15, &chassis_d27);
    let chassis_d15: Vec<f64> = chassis_d27[0..D15_DIM].to_vec();
    let chassis_q19 = project_q19_rust(&chassis_d15, &chassis_d27);

    let op_model_cos = cosine_sim(&op_d15, &model_d15);
    let op_chassis_cos = cosine_sim(&op_d15, &chassis_d15);
    let model_chassis_cos = cosine_sim(&model_d15, &chassis_d15);
    let symmetric_discordance_js = js_divergence_norm(&op_q19, &model_q19);
    let bilateral_desert = clip(1.0 - 0.5 * (op_chassis_cos + model_chassis_cos), 0.0, 2.0);
    let co_evolution_signal = clip(op_model_cos * (1.0 - symmetric_discordance_js), -1.0, 1.0);

    let out = PyDict::new(py);
    out.set_item("op_q19", op_q19)?;
    out.set_item("model_q19", model_q19)?;
    out.set_item("chassis_q19", chassis_q19)?;
    out.set_item("op_model_cosine", op_model_cos)?;
    out.set_item("op_chassis_cosine", op_chassis_cos)?;
    out.set_item("model_chassis_cosine", model_chassis_cos)?;
    out.set_item("symmetric_discordance_js", symmetric_discordance_js)?;
    out.set_item("bilateral_desert", bilateral_desert)?;
    out.set_item("co_evolution_signal", co_evolution_signal)?;
    Ok(out)
}

fn read_psi(path: &str) -> f64 {
    if let Ok(s) = fs::read_to_string(path) {
        for tok in s.split_whitespace() {
            if let Some(v) = tok.strip_prefix("avg10=") {
                return v.parse::<f64>().unwrap_or(0.0);
            }
        }
    }
    0.0
}

fn read_nvidia_smi() -> (f64, f64, f64) {
    if let Ok(out) = Command::new("nvidia-smi")
        .args([
            "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu",
            "--format=csv,noheader,nounits",
        ])
        .output()
    {
        let txt = String::from_utf8_lossy(&out.stdout);
        if let Some(line) = txt.lines().next() {
            let parts: Vec<f64> = line
                .split(',')
                .filter_map(|p| p.trim().parse::<f64>().ok())
                .collect();
            if parts.len() >= 4 {
                let vram = if parts[2] > 0.0 { parts[1] / parts[2] } else { 0.0 };
                return (parts[0] / 100.0, vram, parts[3]);
            }
        }
    }
    (0.0, 0.0, 0.0)
}

fn read_cpu_load_frac() -> f64 {
    let load1 = fs::read_to_string("/proc/loadavg")
        .ok()
        .and_then(|s| s.split_whitespace().next().and_then(|v| v.parse::<f64>().ok()))
        .unwrap_or(0.0);
    let ncpus = fs::read_to_string("/proc/cpuinfo")
        .ok()
        .map(|s| s.lines().filter(|l| l.starts_with("processor")).count())
        .unwrap_or(1)
        .max(1) as f64;
    clip(load1 / ncpus, 0.0, 1.0)
}

#[pyfunction]
pub fn read_live_chassis<'py>(py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
    let mem_total = fs::read_to_string("/proc/meminfo")
        .ok()
        .and_then(|s| {
            s.lines()
                .find(|l| l.starts_with("MemTotal:"))
                .and_then(|l| l.split_whitespace().nth(1).and_then(|v| v.parse::<f64>().ok()))
        })
        .unwrap_or(0.0);
    let mem_avail = fs::read_to_string("/proc/meminfo")
        .ok()
        .and_then(|s| {
            s.lines()
                .find(|l| l.starts_with("MemAvailable:"))
                .and_then(|l| l.split_whitespace().nth(1).and_then(|v| v.parse::<f64>().ok()))
        })
        .unwrap_or(0.0);
    let mem_used_frac = if mem_total > 0.0 { 1.0 - mem_avail / mem_total } else { 0.0 };

    let cpu_psi = read_psi("/proc/pressure/cpu");
    let io_psi = read_psi("/proc/pressure/io");
    let mem_psi = read_psi("/proc/pressure/memory");

    let temp_c = fs::read_dir("/sys/class/thermal")
        .ok()
        .and_then(|rd| {
            for e in rd.flatten() {
                let p = e.path().join("temp");
                if let Ok(s) = fs::read_to_string(&p) {
                    if let Ok(m) = s.trim().parse::<f64>() {
                        return Some(m / 1000.0);
                    }
                }
            }
            None
        })
        .unwrap_or(0.0);

    let (gpu_util, vram_frac, gpu_temp) = read_nvidia_smi();
    let temp_celsius = if gpu_temp > 0.0 { gpu_temp } else { temp_c };

    let swap_total_gb = fs::read_to_string("/proc/meminfo")
        .ok()
        .and_then(|s| {
            s.lines()
                .find(|l| l.starts_with("SwapTotal:"))
                .and_then(|l| l.split_whitespace().nth(1).and_then(|v| v.parse::<f64>().ok()))
        })
        .unwrap_or(0.0)
        / 1_048_576.0;

    let pressure_level = if vram_frac > 0.95 || mem_psi > 50.0 || io_psi > 50.0 {
        "critical"
    } else if vram_frac > 0.85 || mem_psi > 20.0 || cpu_psi > 30.0 {
        "elevated"
    } else {
        "normal"
    };

    let cpu_load_frac = read_cpu_load_frac();
    let out = PyDict::new(py);
    out.set_item("cpu_load_frac", cpu_load_frac)?;
    out.set_item("gpu_util", clip(gpu_util, 0.0, 1.0))?;
    out.set_item("mem_used_frac", clip(mem_used_frac, 0.0, 1.0))?;
    out.set_item("vram_used_frac", clip(vram_frac, 0.0, 1.0))?;
    out.set_item("temp_celsius", temp_celsius)?;
    out.set_item("psi_cpu", cpu_psi)?;
    out.set_item("psi_io", io_psi)?;
    out.set_item("psi_mem", mem_psi)?;
    out.set_item("swap_total_gb", swap_total_gb)?;
    out.set_item("pressure_level", pressure_level)?;
    Ok(out)
}
