use std::env;
use std::fs;
use std::process;

fn count_valid_lines(content: &str) -> usize {
    content
        .lines()
        .filter(|line| line.contains("INFO") || line.contains("WARN") || line.contains("ERROR"))
        .count()
}

fn run(path: &str) -> Result<usize, String> {
    let content = fs::read_to_string(path).map_err(|_| format!("Cannot open file: {}", path))?;
    Ok(count_valid_lines(&content))
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 {
        eprintln!("Usage: rust_exam_ref <logfile>");
        process::exit(2);
    }

    match run(&args[1]) {
        Ok(n) => println!("valid_lines={}", n),
        Err(msg) => {
            eprintln!("{}", msg);
            process::exit(2);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::count_valid_lines;

    #[test]
    fn counts_known_levels() {
        let input = "INFO boot\nDEBUG trace\nWARN high\nERROR panic\n";
        assert_eq!(count_valid_lines(input), 3);
    }

    #[test]
    fn counts_zero_on_empty() {
        assert_eq!(count_valid_lines(""), 0);
    }
}
