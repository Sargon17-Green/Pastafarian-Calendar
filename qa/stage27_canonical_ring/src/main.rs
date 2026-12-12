#![forbid(unsafe_code)]

use rust_az_stage27_canonical_ring_qa::pick_in;
use std::io::{self, BufRead, BufWriter, Write};

fn main() -> io::Result<()> {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = line?;
        let fields: Vec<&str> = line.split('\t').collect();
        assert_eq!(fields.len(), 5, "Giriş sütunlarının sayı");
        let m: u128 = fields[1].parse().expect("M");
        let n: u128 = fields[2].parse().expect("N");
        let first: u128 = fields[3].parse().expect("first");
        let step: i8 = fields[4].parse().expect("step");
        match pick_in(m, first, step, n) {
            Some(result) => writeln!(
                out,
                "{}\t{}\t{}\t{}",
                fields[0], result.accepted, result.rejected_steps, result.rank
            )?,
            None => writeln!(out, "{}\tERR", fields[0])?,
        }
    }
    out.flush()
}
